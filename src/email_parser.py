import base64

def extract_email_data(message):
    headers = message["payload"]["headers"]
    data = {}

    for h in headers:
        name = h["name"].lower()
        if name == "from":
            data["from"] = h["value"]
        elif name == "subject":
            data["subject"] = h["value"]
        elif name == "date":
            data["date"] = h["value"]

    body = ""
    parts = message["payload"].get("parts", [])
    for p in parts:
        if p["mimeType"] == "text/plain" and "data" in p["body"]:
            body = base64.urlsafe_b64decode(p["body"]["data"]).decode("utf-8", errors="ignore")
            break

    data["content"] = body.strip()
    return data
