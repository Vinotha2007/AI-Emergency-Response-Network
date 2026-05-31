from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_report(severity, hospital, recommendation):

    pdf = SimpleDocTemplate("Emergency_Report.pdf")

    styles = getSampleStyleSheet()

    content = []

    content.append(Paragraph("AI Emergency Response Report", styles['Title']))
    content.append(Spacer(1, 12))

    content.append(Paragraph(f"<b>Severity:</b> {severity}", styles['Normal']))
    content.append(Paragraph(f"<b>Nearest Hospital:</b> {hospital}", styles['Normal']))
    content.append(Paragraph(f"<b>Recommendation:</b> {recommendation}", styles['Normal']))

    pdf.build(content)

    return "Emergency_Report.pdf"