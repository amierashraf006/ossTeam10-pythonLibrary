"""Core functions for receiptsort financial document extraction."""

import csv
import io
import os
from pathlib import Path
from typing import List, Literal
from zipfile import ZipFile

from google import genai
from google.genai import types
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pydantic import BaseModel, Field

DEFAULT_CATEGORIES = [
    "Transportation", 
    "Food & Dining", 
    "Utilities", 
    "Office & Supplies", 
    "IT & Hardware", 
    "Banking & Finance", 
    "Accommodation", 
    "Others"
]

SUPPORTED_EXTENSIONS = {".jpeg", ".jpg", ".png", ".pdf", ".csv", ".xlsx"}

MIME_TYPES = {
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".pdf": "application/pdf",
}


EXTRACTION_PROMPT = """
You are an expert financial document parser and bookkeeper.

Analyze the provided financial document (receipt, invoice, bank slip, statement, or ledger)
and extract every distinct financial transaction into the requested structured JSON schema.

Rules:
1. Extract Date in YYYY-MM-DD format and Time in HH:MM 24-hour format.
   Use '--:--' if the time is unavailable.
2. Classify each transaction using only one of the allowed Category values provided.
   Do not create, modify, or invent categories.
3. Set AI_Inferred to 'Yes' if you inferred the Category from the vendor or document context
   rather than finding it explicitly printed on the document. Otherwise, set it to 'No'.
4. Ensure Subtotal, Tax, and Total_Amount are numeric floats.
   Use 0.0 if the subtotal or tax is unavailable or not itemized.
5. Use standard 3-letter ISO currency codes (e.g., USD, MYR, KRW, EUR, SGD).
6. Extract all available information accurately. Do not invent missing details.
7. Return every distinct financial transaction found in the document.
8. Follow the requested JSON schema exactly.

Allowed Category values:
{categories}
"""


class FinancialDocument(BaseModel):
    """Structured schema representing a single extracted financial transaction."""

    Date: str = Field(description="Transaction date in YYYY-MM-DD format.")
    Time: str = Field(description="Transaction time in HH:MM format, or '--:--'.")
    Receipt_Number: str = Field(description="Receipt, invoice, or reference number.")
    Type: Literal[
        "Cash Bill", "Receipt", "Cheque Stub", "Payment Voucher",
        "Petty Cash Voucher", "Cash Register Slip", "Bank Slip",
        "Money Transfer Slip", "Electronic Banking Slip", "Online Transaction",
        "Debit Advice", "Credit Advice", "Memorandum", "Invoice",
        "Debit Note", "Credit Note", "Utility Bill", "Customer Folio", "Other"
    ]
    Vendor: str = Field(description="Merchant, bank, or issuer name.")
    Category: str = Field(description="General expense category.")
    Sub_Category: str = Field(description="Specific expense sub-category.")
    Subtotal: float = Field(description="Amount before tax.")
    Tax: float = Field(description="Total tax amount.")
    Total_Amount: float = Field(description="Grand total amount.")
    Currency: str = Field(description="3-letter ISO currency code.")
    Payment_Method: str = Field(description="Payment method used.")
    AI_Inferred: Literal["Yes", "No"] = Field(description="'Yes' if category was inferred.")


class DocumentBatch(BaseModel):
    """Batch container holding multiple extracted financial documents."""

    items: List[FinancialDocument]

def extract_zip(zip_path: str | Path, extract_dir: str | Path) -> List[Path]:
    """Extract supported financial document files from a ZIP archive.

    Args:
        zip_path (str | Path): Path to the input .zip file.
        extract_dir (str | Path): Directory where extracted files will be saved.
    
    Returns:
        List[Path]: List of paths to valid extracted document files.
    
    Raises:
        FileNotFoundError: If ``zip_path`` does not exist.
    
    Examples:
        >>> files = extract_zip("samples.zip", "temp_docs")
        >>> isinstance(files, list)
        True
    """
    zip_path = Path(zip_path)

    if not zip_path.exists():
        raise FileNotFoundError(f"File not found: {zip_path}")

    extract_dir = Path(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)

    with ZipFile(zip_path, "r") as zip_file:
        extracted_file = []
        for file_info in zip_file.infolist():    
            file_path = Path(file_info.filename)
            extension = file_path.suffix.lower()
            if extension not in SUPPORTED_EXTENSIONS:
                continue
            if any(part == "__MACOSX" or part.startswith(".") for part in file_path.parts):
                continue
            destination = (extract_dir / file_path).resolve()
            resolved_extract_dir = extract_dir.resolve()
            if not destination.is_relative_to(resolved_extract_dir):
                continue
            
            extracted_path = zip_file.extract(file_info, extract_dir)
            extracted_file.append(Path(extracted_path))
    return sorted(extracted_file)

def _tabular_file_to_text(file_path: Path) -> str:
    """Convert a CSV or Excel file into a readable CSV-formatted text string.
    Args:
        file_path (Path): Path to a ``.csv`` or ``.xlsx`` spreadsheet file.
    Returns:
        str: Plain-text representation of all non-empty rows across sheets.
    Raises:
        OSError: If the file cannot be read or opened.
    Examples:
        >>> text = _tabular_file_to_text(Path("transactions.csv"))
        >>> isinstance(text, str)
        True
    """
    if file_path.suffix.lower() == ".csv":
        return file_path.read_text(encoding="utf-8-sig", errors="replace")
    wb = openpyxl.load_workbook(file_path, data_only=True)
    output = io.StringIO()
    writer = csv.writer(output)
    for sheet_name in wb.sheetnames:
        writer.writerow([f"--- Sheet: {sheet_name} ---"])
        for row in wb[sheet_name].iter_rows(values_only=True):
            if any(cell is not None for cell in row):
                writer.writerow(["" if cell is None else str(cell) for cell in row])
    return output.getvalue()

def _get_categories(categories):
    if categories is None:
        return DEFAULT_CATEGORIES

    if not categories or not all(
        isinstance(c, str) and c.strip() for c in categories
    ):
        raise ValueError("Categories must be a non-empty list of strings.")

    categories = [c.strip() for c in categories]

    if len(categories) != len(set(categories)):
        raise ValueError("Categories cannot contain duplicates.")

    return categories

def parse_document(
    file_path: str | Path,
    api_key: str | None = None,
    client: genai.Client | None = None,
    categories: List[str] | None = None
    ) -> List[dict]:
    
    """Extract and categorize financial transactions from a single file using Gemini.

    Args:
        file_path (str | Path): Path to an image, PDF, CSV, or Excel file.
        api_key (str | None): The API key for accessing the Gemini service.
        client (genai.Client | None): The Gemini client instance.
        categories (List[str] | None): The list of categories to filter transactions.

    Returns:
        List[dict]: Extracted transaction records matching ``FinancialDocument``.

    Raises:
        FileNotFoundError: If ``file_path`` does not exist.
        ValueError: If the file extension is not supported or the API key is missing.

    Examples:
        >>> records = parse_document("receipt.jpg")
        >>> "Total_Amount" in records[0]
        True
    """

    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")

    categories = _get_categories(categories)
    prompt = EXTRACTION_PROMPT.format(categories=", ".join(categories))

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension '{ext}'. Supported types: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    if client is None:
        resolved_api_key = (
            api_key 
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
        )
        if not resolved_api_key:
            raise ValueError(
                "Missing Gemini API key. Get a free key at https://aistudio.google.com/api-keys, "
                "then either pass `api_key='...'` to parse_document() or set the GEMINI_API_KEY environment variable."
            )
        client = genai.Client(api_key=resolved_api_key)

    if ext in MIME_TYPES:
        document_part = types.Part.from_bytes(
            data=path.read_bytes(),
            mime_type=MIME_TYPES[ext],
        )
        contents = [prompt, document_part]
    else:
        tabular_text = _tabular_file_to_text(path)
        contents = [f"{prompt}\n\nDocument Data ({path.name}):\n{tabular_text}"]

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=DocumentBatch,
            temperature=0.1,
        ),
    )

    batch = DocumentBatch.model_validate_json(response.text)
    for item in batch.items:
        if item.Category not in categories:
            item.Category = "Other"
    return [item.model_dump() for item in batch.items]

def export_to_excel(records: List[dict], output_path: str | Path) -> Path:
    """Save extracted financial records into a formatted master Excel file.

    Args:
        records (List[dict]): List of transaction dictionaries to export.
        output_path (str | Path): Destination path for the output .xlsx file.

    Returns:
        Path: Path to the newly generated Excel spreadsheet.

    Raises:
        ValueError: If ``records`` is empty.

    Examples:
        >>> out = export_to_excel([{"Vendor": "Grab", "Total_Amount": 15.0}], "out.xlsx")
        >>> out.name
        'out.xlsx'
    """
    if not records:
        raise ValueError("Records cannot be empty.")

    columns = list(FinancialDocument.model_fields)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Transactions"

    worksheet.append(columns)

    for record in records:
        row = [record.get(col) for col in columns]
        worksheet.append(row)

    for cell in worksheet[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="E2F0D9"
        )

    for row in worksheet.iter_rows(min_row=2, min_col=8, max_col=10):
        for cell in row:
            cell.number_format = "#,##0.00"

    for column_cells in worksheet.columns:
        max_length = 0

        for cell in column_cells:
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))

        column_letter = column_cells[0].column_letter
        worksheet.column_dimensions[column_letter].width = max_length + 2

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    workbook.save(output_path)
    return output_path
