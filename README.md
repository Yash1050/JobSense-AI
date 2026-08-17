# Job Application Digest Agent

An AI-powered daily digest for your job search. It reads job-related emails from Gmail, analyzes them with a CrewAI agent, then saves a text/PDF report and emails the PDF to you.

## What it does

1. Fetches job application emails from the last 24 hours (applications, interviews, offers, rejections, acknowledgements)
2. Produces a structured digest with summary, per-email breakdown, action items, sentiment, and advice
3. Saves the report under `digests/` as `.txt` and `.pdf`
4. Emails the PDF via Gmail SMTP

## Project structure

```
JobApplication/
|-- src/
|   |-- main.py                 # Entry point
|   |-- crew.py                 # CrewAI crew definition
|   |-- config/
|   |   |-- agents.yaml         # Agent role and goals
|   |   `-- tasks.yaml          # Digest task instructions
|   `-- tools/
|       |-- gmail_tool.py       # Gmail reader
|       |-- pdf_generator.py    # PDF report builder
|       `-- email_sender.py     # SMTP email delivery
|-- digests/                    # Generated reports
|-- requirements.txt
|-- .env                        # Email credentials (not committed)
|-- credentials.json            # Google OAuth client (not committed)
`-- token.pickle                # Gmail auth token (not committed)
```

## Prerequisites

- Python 3.10+
- A Gmail account
- A [Google Cloud](https://console.cloud.google.com/) project with the Gmail API enabled
- An LLM API key for CrewAI (for example OpenAI), set the way your CrewAI install expects

## Setup

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
pip install python-dotenv
```

### 2. Google Gmail API

1. Create a project in Google Cloud Console
2. Enable the **Gmail API**
3. Create **OAuth 2.0 Client ID** credentials (Desktop app)
4. Download the JSON file and save it in the project root as `credentials.json`

On first run, a browser window opens so you can authorize Gmail access. A `token.pickle` file is created afterward for reuse.

### 3. Environment variables

Create a `.env` file in the project root:

```env
SENDER_EMAIL=your-email@gmail.com
SENDER_APP_PASSWORD=your-gmail-app-password
RECEIVER_EMAIL=your-email@gmail.com
```

Use a [Gmail App Password](https://support.google.com/accounts/answer/185833) for `SENDER_APP_PASSWORD` (not your normal account password).

Also configure whatever LLM keys CrewAI needs (for example `OPENAI_API_KEY`) in the same `.env` or your environment.

## Run

From the `src` directory:

```bash
cd src
python main.py
```

The agent will:

- Scan Gmail for recent job emails
- Write `digests/digest_YYYYMMDD_HHMM.txt` and `.pdf`
- Email the PDF to `RECEIVER_EMAIL`

## Security

These files contain secrets and are ignored by git:

- `.env`
- `credentials.json`
- `token.pickle`
- `venv/`

Never commit them to GitHub.

## Notes

- The Gmail search looks for subjects related to applications, interviews, offers, rejections, and similar phrases from the last 24 hours (up to 20 messages).
- Digests are stored in the `digests/` folder for later review.
