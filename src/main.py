from crew import JobEmailAgentCrew
from tools.pdf_generator import generate_pdf
from tools.email_sender import send_digest_email
from datetime import datetime

def run():
    print("🔍 Reading your job application emails...")
    result = JobEmailAgentCrew().crew().kickoff()

    content = str(result)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")

    # Save text version
    with open(f"digests/digest_{timestamp}.txt", "w") as f:
        f.write(content)

    # Generate PDF
    pdf_path = f"digests/digest_{timestamp}.pdf"
    generate_pdf(content, pdf_path)

    # Email the PDF
    send_digest_email(pdf_path)

    print("\n Done! Digest generated and emailed to Yash.")

if __name__ == "__main__":
    # Create digests folder if not exists
    import os
    os.makedirs("digests", exist_ok=True)
    run()