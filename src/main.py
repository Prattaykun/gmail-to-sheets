import json
import os
from gmail_service import get_gmail_service, TOKEN_FILE
from sheets_service import append_rows, get_sheets_service
from email_parser import extract_email_data
from config import SPREADSHEET_ID, SHEET_NAME, STATE_FILE, SUBJECT_FILTER
from google.oauth2.credentials import Credentials

def load_state():
    if os.path.exists(STATE_FILE):
        return json.load(open(STATE_FILE))
    return {"processed_ids": []}

def save_state(state):
    json.dump(state, open(STATE_FILE, "w"))

def main():
    gmail = get_gmail_service()
    state = load_state()

    query = "is:unread in:inbox"
    if SUBJECT_FILTER:
        query += f' subject:{SUBJECT_FILTER}'

    results = gmail.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    rows = []

    for m in messages:
        if m["id"] in state["processed_ids"]:
            continue

        msg = gmail.users().messages().get(userId="me", id=m["id"], format="full").execute()
        data = extract_email_data(msg)

        rows.append([
            data.get("from", ""),
            data.get("subject", ""),
            data.get("date", ""),
            data.get("content", "")
        ])

        gmail.users().messages().modify(
            userId="me",
            id=m["id"],
            body={"removeLabelIds": ["UNREAD"]}
        ).execute()

        state["processed_ids"].append(m["id"])

    if rows:
        creds = Credentials.from_authorized_user_file(TOKEN_FILE)
        sheets = get_sheets_service(creds)
        append_rows(sheets, SPREADSHEET_ID, SHEET_NAME, rows)

    save_state(state)

if __name__ == "__main__":
    main()
