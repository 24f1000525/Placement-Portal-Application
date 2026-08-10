import smtplib
from email.message import EmailMessage
from flask import current_app


def send_email(recipient, subject, html):
    message = EmailMessage()
    message["From"] = current_app.config["MAIL_SENDER"]
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content("Please view this message in an HTML-capable email client.")
    message.add_alternative(html, subtype="html")
    with smtplib.SMTP(current_app.config["MAIL_HOST"], current_app.config["MAIL_PORT"], timeout=10) as smtp:
        smtp.send_message(message)
