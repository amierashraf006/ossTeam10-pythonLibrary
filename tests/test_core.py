
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import openpyxl
import pytest
from pydantic import ValidationError
from typing import Any


from receiptsort.core import (
    DocumentBatch,
    FinancialDocument,
    export_to_excel,
    extract_zip,
    parse_document,
)

DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def sample_record() -> dict:
    """Return a valid dictionary matching FinancialDocument."""
    return {
        "Date": "2026-11-30",
        "Time": "14:20",
        "Receipt_Number": "INV-2026-001",
        "Type": "Receipt",
        "Vendor": "Starbucks",
        "Category": "Food & Dining",
        "Sub_Category": "Coffee & Snacks",
        "Subtotal": 5.00,
        "Tax": 0.50,
        "Total_Amount": 5.50,
        "Currency": "USD",
        "Payment_Method": "Credit Card",
        "AI_Inferred": "Yes",
    }


@pytest.fixture
def sample_zip(tmp_path: Path) -> Path:
    """Create a temporary ZIP archive containing valid and ignored files."""
    zip_path = tmp_path / "receipts.zip"
    sample_img = DATA_DIR / "test_image.png"
    img_bytes = sample_img.read_bytes() if sample_img.exists() else b"fake-png-bytes"

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("receipt_01.png", img_bytes)
        zf.writestr("nested/statement.csv", "Date,Vendor,Amount\n2026-11-30,Grab,12.00\n")
        zf.writestr("__MACOSX/._receipt_01.png", b"junk")
        zf.writestr("notes.txt", "unsupported file")

    return zip_path


# ---------------------------------------------------------------------------
# 1. Pydantic Schema Tests (Pass immediately on main)
# ---------------------------------------------------------------------------

def test_financial_document_schema_valid(sample_record: dict):
    doc = FinancialDocument(**sample_record)
    assert doc.Vendor == "Starbucks"
    assert doc.Category == "Food & Dining"
    assert doc.Total_Amount == 5.50


def test_financial_document_accepts_custom_category(sample_record: dict):
    sample_record["Category"] = "Entertainment"
    doc = FinancialDocument(**sample_record)
    assert doc.Category == "Entertainment"


def test_document_batch_schema(sample_record: dict):
    batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    assert len(batch.items) == 1
    assert batch.items[0].Receipt_Number == "INV-2026-001"


# ---------------------------------------------------------------------------
# 2. extract_zip
# ---------------------------------------------------------------------------

def test_extract_zip_filters_supported_files(sample_zip: Path, tmp_path: Path):
    out_dir = tmp_path / "extracted"
    files = extract_zip(sample_zip, out_dir)

    names = [f.name for f in files]
    assert "receipt_01.png" in names
    assert "statement.csv" in names
    assert "notes.txt" not in names
    assert not any("__MACOSX" in str(f) for f in files)

def test_extract_zip_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        extract_zip(tmp_path / "does_not_exist.zip", tmp_path / "out")

def test_extract_zip_returns_sorted_paths(sample_zip: Path, tmp_path: Path):
    out_dir = tmp_path / "extracted"
    files = extract_zip(sample_zip, out_dir)

    assert files == sorted(files)
# ---------------------------------------------------------------------------
# 3. parse_document
# ---------------------------------------------------------------------------

def test_parse_document_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        parse_document(tmp_path / "missing_receipt.jpg")


def test_parse_document_unsupported_extension_raises(tmp_path: Path):
    bad_file = tmp_path / "readme.txt"
    bad_file.write_text("hello", encoding="utf-8")

    with pytest.raises(ValueError):
        parse_document(bad_file)


def test_parse_document_missing_api_key_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    with pytest.raises(ValueError, match="Missing Gemini API key"):
        parse_document(img_path)


def test_parse_document_mimetype_returns_structured_dicts(
    sample_record: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-env-key")
    img_path = DATA_DIR / "test_image.png"

    if not img_path.exists():
        img_path = tmp_path / "fallback.png"
        img_path.write_bytes(b"fake-image")

    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    with patch("receiptsort.core.genai.Client") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.models.generate_content.return_value = mock_response

        records = parse_document(img_path)

    mock_client_cls.assert_called_once_with(api_key="fake-env-key")
    assert isinstance(records, list)
    assert len(records) == 1
    assert records[0]["Vendor"] == "Starbucks"
    assert records[0]["Category"] == "Food & Dining"


def test_parse_document_csv_returns_structured_dicts(
    sample_record: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-env-key")
    csv_path = tmp_path / "statement.csv"
    csv_path.write_text("Date,Vendor,Amount\n2026-12-02,Starbucks,5.50\n", encoding="utf-8")

    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    with patch("receiptsort.core.genai.Client") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.models.generate_content.return_value = mock_response

        records = parse_document(csv_path)

    assert len(records) == 1
    assert records[0]["Receipt_Number"] == "INV-2026-001"


def test_parse_document_explicit_api_key_overrides_env(
    sample_record: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "env-key")
    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    with patch("receiptsort.core.genai.Client") as mock_client_cls:
        mock_client = mock_client_cls.return_value
        mock_client.models.generate_content.return_value = mock_response

        records = parse_document(img_path, api_key="explicit-key")

    mock_client_cls.assert_called_once_with(api_key="explicit-key")
    assert len(records) == 1


def test_parse_document_uses_injected_client(
    sample_record: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    custom_client = MagicMock()
    custom_client.models.generate_content.return_value = mock_response

    with patch("receiptsort.core.genai.Client") as mock_client_cls:
        records = parse_document(img_path, client=custom_client)

    mock_client_cls.assert_not_called()
    assert len(records) == 1
    assert records[0]["Vendor"] == "Starbucks"


def test_parse_document_custom_categories(
    sample_record: dict, tmp_path: Path
):
    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    sample_record["Category"] = "Entertainment"
    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    custom_client = MagicMock()
    custom_client.models.generate_content.return_value = mock_response

    records = parse_document(
        img_path,
        client=custom_client,
        categories=["Food", "Entertainment", "Other"],
    )

    assert records[0]["Category"] == "Entertainment"
    call_kwargs = custom_client.models.generate_content.call_args.kwargs
    assert "Entertainment" in str(call_kwargs["contents"])


def test_parse_document_unlisted_category_falls_back_to_other(
    sample_record: dict, tmp_path: Path
):
    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    sample_record["Category"] = "UnlistedCategory"
    mock_batch = DocumentBatch(items=[FinancialDocument(**sample_record)])
    mock_response = MagicMock()
    mock_response.text = mock_batch.model_dump_json()

    custom_client = MagicMock()
    custom_client.models.generate_content.return_value = mock_response

    records = parse_document(
        img_path,
        client=custom_client,
        categories=["Food", "Entertainment"],
    )

    assert records[0]["Category"] == "Other"


def test_parse_document_invalid_categories_raises(tmp_path: Path):
    img_path = tmp_path / "receipt.png"
    img_path.write_bytes(b"fake-image")

    with pytest.raises(ValueError):
        parse_document(img_path, api_key="fake-key", categories=[])

    with pytest.raises(ValueError):
        parse_document(img_path, api_key="fake-key", categories=["   "])
# ---------------------------------------------------------------------------
# 4. export_to_excel
# ---------------------------------------------------------------------------

def test_export_to_excel_creates_valid_workbook(sample_record: dict, tmp_path: Path):
    out_xlsx = tmp_path / "output.xlsx"
    result = export_to_excel([sample_record], out_xlsx)

    assert result == out_xlsx
    assert out_xlsx.exists()

    wb = openpyxl.load_workbook(out_xlsx)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    assert "Vendor" in headers
    assert "Category" in headers
    assert "Total_Amount" in headers
    assert ws.max_row == 2


def test_export_to_excel_empty_records_raises(tmp_path: Path):
    with pytest.raises(ValueError):
        export_to_excel([], tmp_path / "empty.xlsx")