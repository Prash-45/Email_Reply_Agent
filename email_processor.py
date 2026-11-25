import base64
import re
from email.header import decode_header
from html.parser import HTMLParser


class EmailHTMLParser(HTMLParser):
    """Extract readable text from HTML while ignoring scripts and styles."""

    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.skip_depth = 0
        self.skip_tags = {"script", "style", "head", "svg"}

    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.skip_depth += 1
        elif tag in {"p", "div", "br", "li", "tr"}:
            self.text_parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.skip_tags and self.skip_depth > 0:
            self.skip_depth -= 1
        elif tag in {"p", "div", "li", "tr"}:
            self.text_parts.append("\n")

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.text_parts.append(data)

    def get_text(self):
        return "".join(self.text_parts)


def decode_header_value(value):
    """Decode encoded email headers into readable text."""

    if not value:
        return ""

    decoded_parts = []

    for part, encoding in decode_header(value):
        if isinstance(part, bytes):
            decoded_parts.append(
                part.decode(encoding or "utf-8", errors="replace")
            )
        else:
            decoded_parts.append(part)

    return "".join(decoded_parts)


def decode_body_data(data):
    """Decode Gmail's Base64URL-encoded body data."""

    if not data:
        return ""

    decoded_bytes = base64.urlsafe_b64decode(data)
    return decoded_bytes.decode("utf-8", errors="replace")


def collect_body_parts(payload):
    """Recursively collect plain-text and HTML body parts."""

    plain_parts = []
    html_parts = []

    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")

    if body_data:
        text = decode_body_data(body_data)

        if mime_type == "text/plain":
            plain_parts.append(text)
        elif mime_type == "text/html":
            html_parts.append(text)

    for part in payload.get("parts", []):
        plain, html = collect_body_parts(part)
        plain_parts.extend(plain)
        html_parts.extend(html)

    return plain_parts, html_parts


def clean_html(html):
    """Convert HTML email content into readable text."""

    parser = EmailHTMLParser()
    parser.feed(html)

    text = parser.get_text()

    # Normalize whitespace and excessive blank lines.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()


def process_email(raw_email):
    """Convert a raw Gmail API message into a clean dictionary."""

    payload = raw_email.get("payload", {})
    headers = payload.get("headers", [])

    header_map = {
        header["name"].lower(): decode_header_value(header.get("value", ""))
        for header in headers
    }

    plain_parts, html_parts = collect_body_parts(payload)

    # Prefer plain text. Use HTML only when plain text is unavailable.
    if plain_parts:
        body = "\n".join(plain_parts)
    elif html_parts:
        body = clean_html("\n".join(html_parts))
    else:
        body = raw_email.get("snippet", "")

    body = body.strip()

    # Prevent unusually long emails from overwhelming the model context.
    max_chars = 6000
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[Email content truncated]"

    return {
        "sender": header_map.get("from", "Unknown sender"),
        "subject": header_map.get("subject", "(No subject)"),
        "date": header_map.get("date", ""),
        "thread_id": raw_email.get("threadId", ""),
        "message_id": raw_email.get("id", ""),
        "body": body,
    }
