# services/notifier.py
import smtplib
from email.mime.text import MIMEText
from config import SMTP_CONFIG, LABELS

def send_report_email(to_email, name, result):
    subject = f"Vash personalnyy prognoz ot ZvezdyPro dlya {name}"
    body = f"""Zdravstvuyte, {name}!

Vash prognoz gotov:
----------------------------------------
{LABELS['sun']}: {result['sun_sign_ru']}
{LABELS['moon']}: {result['moon_sign_ru']}
----------------------------------------
{LABELS['health']}:
{result['health']}

{LABELS['finance']}:
{result['finance']}
----------------------------------------
{LABELS['disclaimer']}

S uvazheniem, komanda ZvezdyPro
"""
    if not SMTP_CONFIG["user"] or not SMTP_CONFIG["pass"]:
        print(f"[EMAIL SIMULATION] Otpravleno na {to_email}")
        return True
    try:
        msg = MIMEText(body, 'plain', 'utf-8')
        msg['Subject'] = subject; msg['From'] = SMTP_CONFIG["user"]; msg['To'] = to_email
        with smtplib.SMTP_SSL(SMTP_CONFIG["server"], SMTP_CONFIG["port"]) as server:
            server.login(SMTP_CONFIG["user"], SMTP_CONFIG["pass"])
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"[EMAIL] Oshibka: {e}")
        return False