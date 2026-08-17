import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def send_digest_email(pdf_path: str):
    sender = os.getenv("SENDER_EMAIL")
    password = os.getenv("SENDER_APP_PASSWORD")
    receiver = os.getenv("RECEIVER_EMAIL")

    now = datetime.now().strftime('%d %B %Y, %I:%M %p')

    # Build email
    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = receiver
    msg['Subject'] = f" Job Application Analysis — {now}"

    body = f"""
Hi Yash,

Your automated job application analysis for {now} is attached as a PDF.

Stay consistent — every application brings you closer! 

Yash's Job Agent
    """
    msg.attach(MIMEText(body, 'plain'))

    # Attach PDF
    with open(pdf_path, 'rb') as f:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename="job_digest_{datetime.now().strftime("%Y%m%d_%H%M")}.pdf"'
        )
        msg.attach(part)

    # Send via Gmail SMTP
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(sender, password)
        smtp.sendmail(sender, receiver, msg.as_string())

    print(f"✅ Email sent to {receiver}")