import json
import os
import time
import logging
from datetime import datetime
from gmail_service import get_gmail_service, TOKEN_FILE
from sheets_service import append_rows, get_sheets_service
from email_parser import extract_email_data
from config import SPREADSHEET_ID, SHEET_NAME, STATE_FILE, SUBJECT_FILTER, MAX_RETRIES, LOG_FILE
from google.oauth2.credentials import Credentials

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def load_state():
    if os.path.exists(STATE_FILE):
        return json.load(open(STATE_FILE))
    return {"processed_ids": []}

def save_state(state):
    json.dump(state, open(STATE_FILE, "w"))

def with_retry(func):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return func()
        except Exception as e:
            logging.error(f"Attempt {attempt} failed: {e}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 * attempt)

def main():
    logging.info("Script started")
    gmail = get_gmail_service()
    state = load_state()

    query = "is:unread in:inbox"
    if SUBJECT_FILTER:
        query += f' subject:{SUBJECT_FILTER}'

    results = with_retry(lambda: gmail.users().messages().list(userId="me", q=query).execute())
    messages = results.get("messages", [])

    rows = []

    for m in messages:
        if m["id"] in state["processed_ids"]:
            continue

        msg = with_retry(lambda: gmail.users().messages().get(
            userId="me", id=m["id"], format="full"
        ).execute())

        data = extract_email_data(msg)

        rows.append([
            data.get("from", ""),
            data.get("subject", ""),
            data.get("date", ""),
            data.get("content", ""),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])


        with_retry(lambda: gmail.users().messages().modify(
            userId="me",
            id=m["id"],
            body={"removeLabelIds": ["UNREAD"]}
        ).execute())

        state["processed_ids"].append(m["id"])
        logging.info(f"Processed email: {m['id']}")

    if rows:
        creds = Credentials.from_authorized_user_file(TOKEN_FILE)
        sheets = get_sheets_service(creds)
        with_retry(lambda: append_rows(sheets, SPREADSHEET_ID, SHEET_NAME, rows))
        logging.info(f"Appended {len(rows)} rows to sheet")

    save_state(state)
    logging.info("Script finished")

if __name__ == "__main__":
    main()
