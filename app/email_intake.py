from email import policy
from email.parser import Parser
from email.utils import parseaddr
from pydantic import BaseModel, Field, AwareDatetime
class EmailInput(BaseModel):
    raw_email: str = Field(min_length=1, max_length=100000)
class EmailPreview(BaseModel):
    subject: str
    sender_name: str
    content: str
    timestamp: AwareDatetime | None = None
def parse_synthetic_email(raw: str) -> EmailPreview:
    message = Parser(policy=policy.default).parsestr(raw)
    part = message.get_body(preferencelist=("plain",))
    if (
        part is None
        or part.get_content_disposition() == "attachment"
    ):
        raise ValueError("Import requires a plain-text email body")
    body = part.get_content().strip()
    if not body:
        raise ValueError("Email body is empty")
    name, _ = parseaddr(str(message.get("From", "")))
    date = getattr(message.get("Date"), "datetime", None)
    if date is not None and date.utcoffset() is None:
        date = None
    return EmailPreview(
        subject=str(message.get("Subject", "(no subject)")),
        sender_name=name or "Unknown brand",
        content=body,
        timestamp=date
    )