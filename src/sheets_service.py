from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from config import SCOPES

def get_sheets_service(creds):
    return build("sheets", "v4", credentials=creds)

def append_rows(service, spreadsheet_id, sheet_name, rows):
    body = {"values": rows}
    service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range=sheet_name,
        valueInputOption="RAW",
        body=body
    ).execute()
