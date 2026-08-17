from crewai.tools import BaseTool
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle, os, base64
from datetime import datetime, timedelta
from pathlib import Path

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CREDENTIALS_PATH = PROJECT_ROOT / "credentials.json"
TOKEN_PATH = PROJECT_ROOT / "token.pickle"

class GmailJobReaderTool(BaseTool):
    name: str = "Gmail Job Application Reader"
    description: str = """
        Reads emails from Gmail from the last 24 hours that are related 
        to job applications, interviews, rejections, or offers.
        Returns the email subjects, senders, and body content.
    """

    def _run(self) -> str:
        creds = None
        if TOKEN_PATH.exists():
            with open(TOKEN_PATH, 'rb') as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not CREDENTIALS_PATH.exists():
                    return f"credentials.json not found at: {CREDENTIALS_PATH}"
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_PATH), SCOPES)
                creds = flow.run_local_server(port=0)
            with open(TOKEN_PATH, 'wb') as token:
                pickle.dump(creds, token)

        service = build('gmail', 'v1', credentials=creds)

        # Search for job-related emails from last 24 hours
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y/%m/%d')
        query = f'after:{yesterday} (subject:application OR subject:interview OR subject:offer OR subject:rejection OR subject:"thank you for applying" OR subject:"we received your application")'

        results = service.users().messages().list(
            userId='me', q=query, maxResults=20).execute()
        messages = results.get('messages', [])

        if not messages:
            return "No job-related emails found in the last 24 hours."

        emails_content = []
        for msg in messages:
            msg_data = service.users().messages().get(
                userId='me', id=msg['id'], format='full').execute()

            headers = msg_data['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown')

            # Extract body
            body = ""
            if 'parts' in msg_data['payload']:
                for part in msg_data['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data', '')
                        body = base64.urlsafe_b64decode(data).decode('utf-8')[:1000]
                        break
            elif 'body' in msg_data['payload']:
                data = msg_data['payload']['body'].get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8')[:1000]

            emails_content.append(f"""
---
From: {sender}
Date: {date}
Subject: {subject}
Body: {body[:500]}...
""")

        return "\n".join(emails_content)