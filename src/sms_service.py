import os
from dotenv import load_dotenv
from twilio.rest import Client

# Load environment variables
load_dotenv()

def send_sms(mobile, message):
    try:
        # Get secrets from environment
        ACCOUNT_SID = os.getenv("TWILIO_SID")
        AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
        FROM_NUMBER = os.getenv("TWILIO_PHONE")

        client = Client(ACCOUNT_SID, AUTH_TOKEN)

        sms = client.messages.create(
            body=message,
            from_=FROM_NUMBER,
            to="+91" + mobile
        )

        print("SMS SID:", sms.sid)
        return {"success": True}

    except Exception as e:
        print("SMS ERROR:", str(e))
        return {"success": False, "error": str(e)}