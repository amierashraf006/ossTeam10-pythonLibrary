"""Core functions for receiptsort financial document extraction."""

from pathlib import Path
from typing import List, Literal
from pydantic import BaseModel, Field
from zipfile import ZipFile
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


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
    Category: Literal[
        "Transportation", "Food & Dining", "Utilities", "Office & Supplies",
        "IT & Hardware", "Banking & Finance", "Accommodation", "Other"
    ]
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

"""Extract supported financial document files from a ZIP archive."""
def extract_zip(zip_path: str | Path, extract_dir: str | Path) -> List[Path]:
    zip_path = Path(zip_path)

    if not zip_path.exists():
        raise FileNotFoundError(f"File not found: {zip_path}")

    extract_dir = Path(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    supported_extensions = {".jpeg", ".jpg", ".png", ".pdf", ".csv", ".xlsx"}

    with ZipFile(zip_path, "r") as zip_file:
        extracted_file = []
        for file_info in zip_file.infolist():    
            file_path = Path(file_info.filename)
            extension = file_path.suffix.lower()
            if extension not in supported_extensions:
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

    """
    Returns:
        List[Path]: List of paths to valid extracted document files.

    Raises:
        FileNotFoundError: If ``zip_path`` does not exist.

    Examples:
        >>> files = extract_zip("samples.zip", "temp_docs")
        >>> isinstance(files, list)
        True
    """
    raise NotImplementedError


def parse_document(file_path: str | Path) -> List[dict]:
    """Extract and categorize financial transactions from a single file using Gemini.

    Args:
        file_path (str | Path): Path to an image, PDF, CSV, or Excel file.

    Returns:
        List[dict]: Extracted transaction records matching ``FinancialDocument``.

    Raises:
        ValueError: If the file extension is not supported.

    Examples:
        >>> records = parse_document("receipt.jpg")
        >>> "Total_Amount" in records[0]
        True
    """
    raise NotImplementedError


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
