import os
import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.header import decode_header
from typing import List, Dict, Any
from sqlalchemy import select

from db.engine import async_session
from db.models import UserSettings

async def get_gmail_credentials():
    import os
    from config import settings
    mail = settings.GMAIL_EMAIL or os.environ.get("GMAIL_EMAIL", "")
    pwd = settings.GMAIL_PASSWORD or os.environ.get("GMAIL_PASSWORD", "")

    if not mail:
        try:
            async with async_session() as session:
                result = await session.execute(select(UserSettings).limit(1))
                user = result.scalar_one_or_none()
                if user and user.email and "@" in user.email:
                    mail = user.email
        except Exception:
            pass

    return mail, pwd


async def list_emails(folder: str = "INBOX", limit: int = 5, query: str = None) -> List[Dict[str, Any]]:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return [{"error": "Gmail email is not configured in settings."}]

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(mail_address, password)

        status, folders = mail.list()
        target_folder = folder
        if folder.lower() == "inbox":
            target_folder = "INBOX"

        select_status, _ = mail.select(target_folder)
        if select_status != "OK":
            mail.select("INBOX")

        search_criterion = "ALL"
        if query:
            q_lower = query.lower().strip()
            if q_lower.startswith("from:"):
                val = query[5:].strip().replace('"', '')
                search_criterion = f'FROM "{val}"'
            elif q_lower.startswith("subject:"):
                val = query[8:].strip().replace('"', '')
                search_criterion = f'SUBJECT "{val}"'
            else:
                val = query.replace('"', '')
                search_criterion = f'TEXT "{val}"'

        status, data = mail.search(None, search_criterion)
        email_ids = data[0].split()
        if not email_ids:
            return [{"message": "No emails found in this folder."}]

        results = []
        for e_id in reversed(email_ids[-limit:]):
            status, msg_data = mail.fetch(e_id, "(RFC822)")
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            subject_header = msg.get("Subject", "")
            subject = ""
            if subject_header:
                decoded = decode_header(subject_header)
                for part, encoding in decoded:
                    if isinstance(part, bytes):
                        subject += part.decode(encoding or "utf-8", errors="ignore")
                    else:
                        subject += part
            else:
                subject = "(No Subject)"

            from_header = msg.get("From", "")
            date_header = msg.get("Date", "")

            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))
                    if content_type == "text/plain" and "attachment" not in content_disposition:
                        payload = part.get_payload(decode=True)
                        if payload:
                            body = payload.decode("utf-8", errors="ignore")
                            break
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    body = payload.decode("utf-8", errors="ignore")

            snippet = body.strip()[:180].replace("\n", " ") if body else ""
            results.append({
                "id": e_id.decode("utf-8") if isinstance(e_id, bytes) else str(e_id),
                "subject": subject,
                "from": from_header,
                "date": date_header,
                "snippet": snippet
            })

        mail.logout()
        return results
    except Exception as e:
        return [{"error": f"Failed to retrieve emails: {str(e)}"}]


async def send_email(to_email: str, subject: str, body: str) -> str:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return "Error: Gmail email is not configured in settings."

    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = mail_address
        msg["To"] = to_email

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(mail_address, password)
        server.sendmail(mail_address, [to_email], msg.as_string())
        server.quit()

        return f"Successfully sent email to '{to_email}' with subject '{subject}'."
    except Exception as e:
        return f"Error sending email: {str(e)}"


async def create_draft(to_email: str, subject: str, body: str) -> str:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return "Error: Gmail email is not configured in settings."

    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = mail_address
        msg["To"] = to_email

        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(mail_address, password)

        select_status, _ = mail.select("[Gmail]/Drafts")
        if select_status != "OK":
            select_status, _ = mail.select("Drafts")

        status, data = mail.append(
            "[Gmail]/Drafts" if select_status == "OK" else "Drafts",
            None,
            None,
            msg.as_string().encode("utf-8")
        )
        mail.logout()

        if status == "OK":
            return f"Successfully created email draft for '{to_email}'."
        return f"Error creating email draft: IMAP append returned status {status}."
    except Exception as e:
        return f"Error creating draft: {str(e)}"


async def get_email_details(email_id: str, folder: str = "INBOX") -> Dict[str, Any]:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return {"error": "Gmail email is not configured in settings."}

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(mail_address, password)

        select_status, _ = mail.select(folder)
        if select_status != "OK":
            mail.select("INBOX")

        status, msg_data = mail.fetch(email_id.encode(), "(RFC822)")
        if status != "OK" or not msg_data or not msg_data[0]:
            mail.logout()
            return {"error": f"Failed to fetch email with ID {email_id}."}

        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        subject_header = msg.get("Subject", "")
        subject = ""
        if subject_header:
            decoded = decode_header(subject_header)
            for part, encoding in decoded:
                if isinstance(part, bytes):
                    subject += part.decode(encoding or "utf-8", errors="ignore")
                else:
                    subject += part
        else:
            subject = "(No Subject)"

        from_header = msg.get("From", "")
        to_header = msg.get("To", "")
        date_header = msg.get("Date", "")
        message_id = msg.get("Message-ID", "")

        body = ""
        html_body = ""
        attachments = []

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                filename = part.get_filename()

                if filename:
                    attachments.append({
                        "filename": filename,
                        "content_type": content_type,
                        "size": len(part.get_payload(decode=True) or b"")
                    })
                elif content_type == "text/plain" and "attachment" not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        body = payload.decode("utf-8", errors="ignore")
                elif content_type == "text/html" and "attachment" not in content_disposition:
                    payload = part.get_payload(decode=True)
                    if payload:
                        html_body = payload.decode("utf-8", errors="ignore")
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode("utf-8", errors="ignore")

        mail.logout()
        return {
            "id": email_id,
            "subject": subject,
            "from": from_header,
            "to": to_header,
            "date": date_header,
            "message_id": message_id,
            "body": body or html_body,
            "attachments": attachments
        }
    except Exception as e:
        return {"error": f"Failed to retrieve email details: {str(e)}"}


async def reply_to_email(to_email: str, subject: str, message_id: str, body: str) -> str:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return "Error: Gmail email is not configured in settings."

    try:
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
        msg["From"] = mail_address
        msg["To"] = to_email
        if message_id:
            msg["In-Reply-To"] = message_id
            msg["References"] = message_id

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(mail_address, password)
        server.sendmail(mail_address, [to_email], msg.as_string())
        server.quit()

        return f"Successfully sent reply to '{to_email}' under thread '{message_id}'."
    except Exception as e:
        return f"Error replying to email: {str(e)}"


async def delete_or_archive_email(email_id: str, action: str, folder: str = "INBOX") -> str:
    mail_address, password = await get_gmail_credentials()
    if not mail_address:
        return "Error: Gmail email is not configured in settings."

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(mail_address, password)

        select_status, _ = mail.select(folder)
        if select_status != "OK":
            mail.logout()
            return f"Error: Folder '{folder}' not found."

        if action.lower() == "delete":
            mail.store(email_id.encode(), "+FLAGS", "\\Deleted")
            mail.expunge()
            mail.logout()
            return f"Successfully deleted email with ID '{email_id}'."
        elif action.lower() == "archive":
            archive_folder = "[Gmail]/All Mail"
            status, _ = mail.copy(email_id.encode(), archive_folder)
            if status != "OK":
                status, _ = mail.copy(email_id.encode(), "Archive")
            mail.store(email_id.encode(), "+FLAGS", "\\Deleted")
            mail.expunge()
            mail.logout()
            return f"Successfully archived email with ID '{email_id}'."
        else:
            mail.logout()
            return f"Error: Unknown action '{action}'. Use 'delete' or 'archive'."
    except Exception as e:
        return f"Error performing action on email: {str(e)}"
