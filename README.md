# ossTeam10-pythonLibrary

## 1. What it does        
Small business owners, accountants, and personal finance managers often spend hours manually sorting through monthly receipts. This library automates document parsing and categorization using Google Gemini AI and Pydantic:

- **ZIP Archive Processing:** Loads a ZIP file containing raw receipt formatted as `.jpg`, `.png`, or `.pdf`.
- **Gemini-Powered Extraction & Classification:** Uses Google Gemini AI to extract structured details (receipt type, receipt number, currency, tax amount, date, and file name) and classifies transactions across 8 core categories: **Transportation, Food & Dining, Utilities, Office & Supplies, IT & Hardware, Banking & Finance, Accommodation, and Other**. Unmatched entries are tagged as `Uncategorized`.
- **Non-Destructive Export:** Saves a new Excel file populated with the structured fields and assigned categories using `openpyxl`.
  
## 2. Installation        <- TestPyPI command today, pip install <name> later
To install the package locally for development, run:
```bash```
pip install -e .

## 3. Quick start         <- five lines, input file to result
Get your receipt sorting and categorization pipeline running locally in under a minute:

1. **Install the package in editable mode and set your Gemini API key:**
   ```bash```
   pip install -e .
   export GEMINI_API_KEY="your_gemini_api_key_here"

2. **Process a ZIP file of receipts into a categorized Excel report:**
from receiptsort.pipeline import process_receipts_zip

# Process the ZIP archive containing raw receipt images/PDFs and export structured data to Excel
process_receipts_zip("receipts.zip", "output_report.xlsx")
print("Processing complete! Categorized receipt report saved to output_report.xlsx")

## 4. Dependencies        <- your import list, with licenses
1. Openpyxl (Read and write and export excel files)
License: MIT

2. RapidFuzz (For fuzzy comparison, text matching and handle typos)
License: MIT

3. PyTesseract (Python wrapper for Tesseract-OCR, read & extract text from images)
License: Apache 2.0

4. Teserract-OCR (Open-Source optical character, scan images to recognise text)
License: Apache 2.0

5. StreamLit (Build and share interactive UI)
License: Apache 2.0

6. The Gemini SDK (Connecting applications to Gemini AI models)
License: Apache 2.0

7. Pydantic (Data validation and parsing, use Python type hints to enforce data schemas)
License: MIT

## 5. Tests               <- TODO (later in this course)
python -m pip install -e . pytest
python -m pytest

## 6. Documentation       <- MkDocs site, API page link
- The project documentation is available on our MkDocs website.
- MkDocssite: https://amierashraf006.github.io/ossTeam10-pythonLibrary
- API page link: https://amierashraf006.github.io/ossTeam10-pythonLibrary/api/

## 7. Release             <- TODO (later in this course)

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
