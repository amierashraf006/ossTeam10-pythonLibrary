# ossTeam10-pythonLibrary

## 1. What it does        
Small business owners, accountants, and personal finance managers often spend considerable time manually organizing financial documents. ReceiptSort automates the extraction and organization of financial transaction data using Google Gemini AI and Pydantic.

The library provides the following features:

- ZIP Archive Processing: Extracts supported financial documents from a ZIP archive, including .jpg, .jpeg, .png, .pdf, .csv, and .xlsx files.

- AI-Powered Data Extraction: Uses Google Gemini AI to identify and extract transaction details, such as dates, receipt numbers, vendors, document types, amounts, currencies, and payment methods.

Transaction Categorization: Automatically assigns categories to extracted transactions. Users can also provide their own category list instead of using the default categories.

AI-Inferred Identification: Identifies whether a transaction's category was inferred by AI rather than explicitly stated in the original document.

Structured Data Validation: Uses Pydantic's FinancialDocument schema to maintain a consistent structure for extracted transaction records.

Excel Export: Exports extracted transaction records into a formatted Excel spreadsheet without modifying the original documents.

## 2. Installation        
ReceiptSort is available on TestPyPI.

Install the package using pip:
```bash
python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ receiptsort==0.2.0
```

The TestPyPI index provides the ReceiptSort package, while the PyPI index provides its dependencies.

## 3. Quick start         
- The following example demonstrates how to extract financial documents from a ZIP archive, parse them using AI, and export the results to Excel.

```python
from receiptsort import extract_zip, parse_document, export_to_excel

# Extract supported documents from a ZIP archive
files = extract_zip("receipts.zip", "extracted_receipts")

# Parse each document using Gemini AI
records = []

for file in files:
    result = parse_document(file)
    records.extend(result)

# Export the extracted records to Excel
export_to_excel(records, "financial_records.xlsx")
```

- Users can provide their own expense categories when parsing documents.

```python
from receiptsort import parse_document

custom_categories = [
    "Travel",
    "Food",
    "Shopping",
    "Education",
    "Others"
]

records = parse_document(
    "receipt.jpg",
    categories=custom_categories
)
```

## 4. Dependencies
ReceiptSort requires Python 3.10 or later.

The library uses the following dependencies:
1. Pillow (HPND License): Handles image files.
2. NumPy (BSD 3-Clause License): Provides numerical computing support.
3. Pydantic (MIT License): Validates and structures extracted financial data.
4. OpenPyXL (MIT License): Creates and exports Excel spreadsheets.
5. Google GenAI SDK (Apache 2.0 License): Connects the library to Google Gemini AI.
6. Pytest (MIT License): Supports automated testing.

These dependencies are installed automatically when ReceiptSort is installed using pip.

## 5. Tests              
To run the automated tests, first clone the repository and navigate to the project directory.

Install the library in editable mode:
```bash
python -m pip install -e .
```

Install pytest:
```bash
python -m pip install pytest
```

Run the test suite:
```bash
python -m pytest
```

These tests help verify that the library functions behave as expected during development.

## 6. Documentation       <- MkDocs site, API page link
The project documentation is available through our MkDocs website:

- MkDocssite: https://amierashraf006.github.io/ossTeam10-pythonLibrary
- API page link: https://amierashraf006.github.io/ossTeam10-pythonLibrary/api/

The documentation provides information about the library, its installation, usage, and available API functions.

## 7. Release
Current version: 0.2.0

ReceiptSort 0.2.0 is published on TestPyPI.
This release includes:
- Updated Google Gemini model.
- Customizable transaction categories.
- Public FinancialDocument schema.

The release process for future versions will be documented as part of the course.

## 8. Team                
1. Team Members & GitHub IDs:
    - Amier Ashraf (@amierashraf006)
    - Farina Nadia (@farinanadiaa)
    - Iman Insyirah (@imaninsyirahsohaimi)
    - Yan Xiyang (@heptapoda)
    - Kim Hyeong-Su (@khs16728)
      
2. Team Rules: 
    - Pull request size:
        - One small function(about 100 changed lines)
    - Review process:
        - Reviewer: Everyone aside from author(minimum 2 people)
        - Time limit: within 48 hours after PR
        - What blocks a merge:
          - At least 1 "Request Change" from reviewer Unresolved conversations in the PR comments

    - Merge:
        - Who presses the button: Team leader
        - Merge Option: Merge Commit (Default)
        - Post-Merge Action: Delete the branch immediately after a successful merge
          
    - Conventions & Communication:
        - Branch Naming: feature/feature-name (e.g., feature/login, feature/ai-integration)
        - Commit Message Format: Conventional Commits style
            - feat: ... (adding a feature or functionality)
            - fix: ... (Fixing a bug or error)
            - docs: ... (Updating documentation only)
            - style: ... (Formatting, missing semicolons, or code style changes (no logic change))
            - refactor: ... (Restructuring code without adding a feature or fixing a bug)
            - test: ... (Adding or updating tests) chore: ... (Maintenance tasks, dependency upgrades, or build config updates)
         
3. AI usage:
    - AI assistance is utilized for drafting code structures, documentation formatting, and debugging under course guidelines.

## 9. License         
- MIT License. See LICENSE for details.
