# ReceiptSorter

## 1. Project topic

### What we want to build

> We will build a Python data processing program that takes a zip file that contains jpg, png and pdf file of uncategorized bank transactions. It will automatically classifies each transaction using keyword matching. Then it will saves a new Excel file with a populated not only category but type of receipt, receipt number, currency, tax amount, date and file name column.

### Users and problem

> Small business owners, accountants, and personal finance managers manually review and categorize hundreds of bank transactions every month. This program automates that repetitive task to save time and reduce manual entry errors.

## 2. Planned features

### Input

> The user provides a zip file containing raw bank transactions stored on their computer in the form of jpg, png and pdfs. 

### Processing

> 1. Read the input Excel file into a pandas DataFrame.
> 2. Analyze the Description field against predefined keyword rules.
> 3. Assign matching category names or tag as "Uncategorized" if no match is found.
> 4. Append a new "Category" column to the dataset.
> 5. Export the dataset as a new Excel file.
>
> 1. Unpack: Extract the ZIP file containing the .jpg, .png, and .pdf receipts.
> 2. Extract: Send the files to Google Gemini AI to parse transaction details.
> 3. Validate: Pass the raw extraction results through Pydantic data models to ensure data integrity.
> 4. Classify & Map: Apply keyword rules or categorization logic to assign budget categories.
> 5. Export: Save the final structured dataset into an Excel file using openpyxl.

### Output

> The program saves a new Excel file with all original data columns preserved plus with multiple categorised column. The original input file remains unchanged.

## 3. Scope
### Features to include (in scope):
> 1. ZIP Archive Processing: Extract and handle input ZIP archives containing .jpg, .png, and .pdf receipt files.
> 2. AI-Powered Document Parsing: Utilize Google Gemini AI to extract unstructured data from receipt images and PDFs (identifying receipt type, receipt number, currency, tax amount, date, and file name).
> 3. Schema Validation & Integrity: Enforce strict data types and field validation on extracted records using Pydantic data models.
> 4. Automatic Classification: Apply core keyword-matching rules to automatically categorize transactions, assigning an "Uncategorized" tag to unmatched or ambiguous entries.
> 5. Excel Read & Write Operations: Build, populate, and export structured multi-row datasets into polished .xlsx spreadsheets using openpyxl and pandas, ensuring columns for Category, Receipt Type, Receipt Number, Currency, Tax Amount, Date, and File Name are cleanly organized.
> 6. Test Validation: Construct mock transaction records and datasets to validate parser and classification accuracy.

### Features to exclude (out of scope):
> 1. Training or deploying custom machine learning/deep learning models for probabilistic reasoning.
> 2. Implementation of a Web Interface (Web UI) or Graphical User Interface (GUI).
> 3. Real-time Bank API Integration.

### Limitation: 
> Undetected or ambiguous transactions may remain as "Uncategorized", so the output Excel file must be reviewed and adjusted manually by the user.

### Usage example

> A user uploads a sample zip file containing diverse transactions, [sample_bank_statement.zip] The system automatically tags budget categories like "Food", "Transport", and "Fixed Costs" and receipt category and outputs [categorized_bank_statement.xlsx]. The user opens the file to verify that the system accurately tags categories and inspects any remaining uncategorized items.
