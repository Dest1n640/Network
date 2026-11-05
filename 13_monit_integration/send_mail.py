"""Ручная отправка письма через тот же SMTP-сервер, что использует Monit."""
import smtplib
from email.message import EmailMessage


def main():
    message = EmailMessage()
    message["From"] = "monit@localhost"
    message["To"] = "admin@localhost"
    message["Subject"] = "Manual notification test"
    message.set_content("Ручная проверка отправки уведомлений администратору.")
    with smtplib.SMTP("mailpit", 1025, timeout=10) as smtp:
        refused = smtp.send_message(message)
        if refused:
            raise RuntimeError(f"SMTP rejected recipients: {refused}")
    print("Письмо принято SMTP-сервером для admin@localhost")


if __name__ == "__main__":
    main()
