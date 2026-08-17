from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape


def _is_numbered_heading(line: str) -> bool:
    """Detect headings like '1. Summary'."""
    if not line:
        return False
    return line[0].isdigit() and "." in line[:3]


def _is_field_heading(line: str) -> bool:
    """Detect common digest header fields."""
    return line.startswith(("From:", "Date:", "Subject:", "Body:"))


def generate_pdf(content: str, output_path: str = "daily_digest.pdf") -> str:
    """Render digest text content into a styled PDF and return output path."""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=18,
        textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=6
    )
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20
    )
    heading_style = ParagraphStyle(
        'HeadingStyle',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor('#16213e'),
        spaceBefore=16,
        spaceAfter=6,
        borderPad=4,
    )
    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=4
    )

    story = []

    # Title
    story.append(Paragraph("📬 Daily Job Application Digest", title_style))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%A, %d %B %Y at %I:%M %p')}",
        date_style
    ))

    # Parse and format content line by line
    for raw_line in content.split('\n'):
        # Escape XML-reserved characters so arbitrary email content renders safely.
        line = escape(raw_line.strip())
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
            continue

        # Section headers and structured fields in generated digest output.
        if _is_numbered_heading(line) or _is_field_heading(line):
            story.append(Paragraph(line, heading_style))
        elif line.startswith('-'):
            # Bullet points
            story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;• {line[1:].strip()}", body_style))
        else:
            story.append(Paragraph(line, body_style))

    doc.build(story)
    print(f"✅ PDF saved to {output_file}")
    return str(output_file)