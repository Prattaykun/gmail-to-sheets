# Gmail to Google Sheets Automation  
**Author:** Prattay Roy Chowdhury  

This project is a Python automation system that reads real unread emails from your Gmail inbox and logs them into a Google Sheet using OAuth 2.0. Each email is appended as a new row containing the sender, subject, date, and plain-text body. The system is safe to run multiple times and never creates duplicate rows.

---

## 🏗️ Architecture Diagram

![Gmail to Google Sheets Architecture](assets/architecture.png)

- `gmail_service.py` – Handles OAuth and Gmail API client  
- `email_parser.py` – Extracts sender, subject, date, body (HTML → Text supported)  
- `sheets_service.py` – Appends rows to Google Sheets  
- `main.py` – Orchestrates the entire workflow  
- `state.json` – Stores processed Gmail message IDs to prevent duplicates  
- `app.log` – Stores timestamped logs of every run  

---

## 🔄 Workflow

1. Authenticate using OAuth 2.0 (browser-based on first run)  
2. Fetch unread emails from Gmail Inbox  
3. Apply optional subject filter  
4. Skip emails already processed (using `state.json`)  
5. Parse sender, subject, date, and body  
6. Convert HTML emails into plain text  
7. Append each email as a new row in Google Sheets  
8. Mark emails as read in Gmail  
9. Save processed message IDs for future runs  

Re-running the script:

- Does NOT duplicate rows  
- Does NOT reprocess old emails  
- Works incrementally and safely  

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.9+ installed  
- A Google account  

---

## 1️⃣ Google Cloud Setup

1. Go to https://console.cloud.google.com  
2. Create a new project (e.g., `GmailToSheetsBot`)  
3. Enable APIs:  
   - Gmail API  
   - Google Sheets API  
4. Configure OAuth Consent Screen:  
   - User type: External  
   - App name: Gmail to Sheets Automation  
   - Support email: your Gmail  
5. Create OAuth Client ID:  
   - Type: Desktop App  
6. Download the JSON file and rename it to:  
```

credentials.json

```
7. Place it inside:  
```

gmail-to-sheets/credentials/credentials.json

```

---

## 2️⃣ Create Google Sheet

1. Create a new Google Sheet  
2. Add headers in Row 1:  
```

From | Subject | Date | Content | Time

```
3. Copy the Sheet ID from the URL:  
```

[https://docs.google.com/spreadsheets/d/SHEET_ID/edit](https://docs.google.com/spreadsheets/d/SHEET_ID/edit)

````
4. Paste it into `config.py`:  
```python
SPREADSHEET_ID = "SHEET_ID"
SHEET_NAME = "Sheet1"
````

---

## 3️⃣ Environment Setup

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

On first run:

* A browser opens
* Google asks for permission
* Click **Allow**
* `token.json` is created automatically

---

## 🔐 OAuth Flow Used

The project uses **InstalledAppFlow (OAuth 2.0 for desktop apps)**.

* `credentials.json` identifies the app
* Browser-based consent lets the user approve access
* Google returns a secure token
* Token is stored in `token.json`
* Subsequent runs are fully automatic

---

## 🛡️ Duplicate Prevention

* Every processed Gmail `message.id` is stored in `state.json`
* Before processing, the script checks this file
* If an ID exists, the email is skipped

This guarantees:

* Append-only behavior
* No duplicate rows
* Safe re-runs

---

## 🧠 State Persistence

Example `state.json`:

```json
{
  "processed_ids": ["18c9d8a2...", "18c9e1f4..."]
}
```

Why this approach:

* Simple and transparent
* No database required
* Works offline
* Fully deterministic

---

## ⭐ Bonus Features Implemented

### 1. Subject-Based Filtering

Configured in `config.py`:

```python
SUBJECT_FILTER = "Invoice"
```

Only emails containing the keyword in subject are processed.

---

### 2. HTML → Plain Text Conversion

Many emails are HTML formatted.
The system detects `text/html` parts and converts them into readable plain text before storing them in Sheets.

This ensures:

* Clean, readable content
* No HTML tags in Sheet

---

### 3. Logging with Timestamps

All runs are logged in `app.log`:

```
2026-01-14 18:02:11 - INFO - Script started
2026-01-14 18:02:14 - INFO - Processed email: 18c9e1f4...
2026-01-14 18:02:15 - INFO - Appended 3 rows to sheet
2026-01-14 18:02:15 - INFO - Script finished
```
Also Timestamps are added to each row in Sheets.
This provides:

* Debug visibility
* Execution trace
* Production-style monitoring

---

### 4. Retry Logic for API Failures

Every Gmail and Sheets API call is wrapped in retry logic:

* Temporary network or quota failures are retried
* Delay increases between attempts
* Script only fails after max retries

This makes the system resilient and production-grade.

---

## ⚠️ Limitations

* Large inbox may require pagination
* Attachments are not processed
* State is local (not cloud-synced)

---

## 🧩 Challenge Faced

Gmail messages are MIME-encoded and deeply nested.
Extracting clean body text required scanning payload parts and decoding Base64 safely.
This was solved by isolating parsing logic and supporting both plain-text and HTML emails.

---

This project demonstrates API integration, OAuth security, idempotent automation, error resilience, and production-grade structure.

```