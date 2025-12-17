
import os
import time
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from datetime import datetime, timedelta

class NotificationManager:
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.from_number = os.getenv("TWILIO_PHONE_NUMBER")
        self.to_number = os.getenv("TARGET_PHONE_NUMBER")
        
        self.client = None
        self.enabled = False
        
        # Debounce cache: {ticker: last_sent_timestamp}
        self.sent_cache = {}
        self.debounce_minutes = 60 

        if self.account_sid and self.auth_token and self.from_number and self.to_number:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                self.enabled = True
                print("Twilio SMS Enabled.")
            except Exception as e:
                print(f"Twilio Initialization Error: {e}")
        else:
            print("Twilio specific environment variables missing. SMS Mock Mode active.")

    def send_sms(self, ticker, price, score):
        """
        Sends an SMS if enabled and not throttled.
        Returns True if sent (or mocked sent), False if throttled/error.
        """
        # Check throttling
        now = time.time()
        last_sent = self.sent_cache.get(ticker, 0)
        
        if (now - last_sent) < (self.debounce_minutes * 60):
            return False # Throttled
            
        message_body = f"🚀 BUY SIGNAL: {ticker} at ${price} (Score: {score}/4)"
        
        if self.enabled and self.client:
            try:
                message = self.client.messages.create(
                    body=message_body,
                    from_=self.from_number,
                    to=self.to_number
                )
                print(f"[SMS SENT] To: {self.to_number} | Msg: {message_body} | SID: {message.sid}")
                self.sent_cache[ticker] = now
                return True
            except TwilioRestException as e:
                print(f"[SMS ERROR] Failed to send to {self.to_number}: {e}")
                return False
        else:
            # Mock Mode
            print(f"[MOCK SMS] To: {self.to_number or 'Unknown'} | Msg: {message_body}")
            self.sent_cache[ticker] = now
            return True
