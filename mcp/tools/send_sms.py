from twilio.rest import Client as TwilioClient
from config import settings


async def send_confirmation_sms(to_number: str, message: str) -> str:
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        return "Twilio credentials not configured. Mocking SMS send: success."

    try:
        client = TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        from_number = settings.TWILIO_PHONE_NUMBER or "+15553456789"
        msg = client.messages.create(
            to=to_number,
            from_=from_number,
            body=message
        )
        return f"SMS message sent successfully (SID: {msg.sid})."
    except Exception as e:
        return f"Failed to send SMS confirmation: {e}"
