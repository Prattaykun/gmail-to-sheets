import base64
import re
# Simple HTML to text conversion(collected)
def html_to_text(html):
    html = re.sub(r"<br\\s*/?>", "\n", html)
    html = re.sub(r"</p>", "\n", html)
    html = re.sub(r"<[^>]+>", "", html)
    return html.strip()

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
        mime = p.get("mimeType", "")
        if "data" in p.get("body", {}):
            raw = base64.urlsafe_b64decode(p["body"]["data"]).decode("utf-8", errors="ignore")
            if mime == "text/plain":
                body = raw
                break
            elif mime == "text/html" and not body:
                body = html_to_text(raw)

    data["content"] = body.strip()
    return data
