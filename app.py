"""
Flask server — serves your website AND handles "Get in Touch" contact form.
Submissions are emailed to your Gmail automatically.

SETUP:
  1. Open config.py and fill in GMAIL_ADDRESS and GMAIL_APP_PASSWORD
  2. Stop the old server (Ctrl+C)
  3. Run: python app.py
  4. Visit: http://localhost:8000/contact
"""

import smtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

from flask import Flask, request, jsonify, send_from_directory, send_file
import config

app = Flask(__name__, static_folder=".")


# ── Static file serving ─────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main website (index.html)."""
    return send_file("index.html")


@app.route("/contact")
def contact_page():
    """Serve the Get in Touch page."""
    return send_file("contact.html")


@app.route("/<path:filename>")
def static_files(filename):
    """Serve any other static files."""
    return send_from_directory(".", filename)


# ── Contact form endpoint ────────────────────────────────────────────────────

@app.route("/contact", methods=["POST"])
def handle_contact():
    """
    Receives JSON from the contact form and emails it to your Gmail.
    Expected JSON: { name, email, subject, message }
    """
    try:
        data = request.get_json(force=True)

        name    = (data.get("name")    or "").strip()
        email   = (data.get("email")   or "").strip()
        subject = (data.get("subject") or "").strip()
        message = (data.get("message") or "").strip()

        # Basic server-side validation
        if not all([name, email, subject, message]):
            return jsonify({"success": False, "error": "All fields are required."}), 400

        # Build and send the email
        _send_email(name, email, subject, message)

        print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] ✅ Message from {name} <{email}> sent to Gmail.")
        return jsonify({"success": True}), 200

    except smtplib.SMTPAuthenticationError:
        print("❌ Gmail authentication failed — check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in config.py")
        return jsonify({"success": False, "error": "Email service error. Please try again later."}), 500

    except Exception as exc:
        print(f"❌ Error: {exc}")
        return jsonify({"success": False, "error": "Server error. Please try again later."}), 500


# ── Email helper ─────────────────────────────────────────────────────────────

def _send_email(sender_name: str, sender_email: str, subject: str, body: str):
    """Send contact form data to the configured Gmail inbox."""

    msg = MIMEMultipart("alternative")
    msg["From"]    = f"Contact Form <{config.GMAIL_ADDRESS}>"
    msg["To"]      = config.RECIPIENT_EMAIL
    msg["Subject"] = f"📬 New Message: {subject}"
    msg["Reply-To"] = f"{sender_name} <{sender_email}>"

    now = datetime.now().strftime("%B %d, %Y at %I:%M %p")

    # Plain-text fallback
    plain = f"""\
New contact form submission
===========================
Name   : {sender_name}
Email  : {sender_email}
Subject: {subject}
Date   : {now}

Message:
{body}
"""

    # Rich HTML email
    html = f"""\
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8"/>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background:#f4f6fb; margin:0; padding:20px; }}
    .wrapper {{ max-width:580px; margin:0 auto; }}
    .card {{
      background:#ffffff;
      border-radius:16px;
      overflow:hidden;
      box-shadow:0 4px 30px rgba(0,0,0,0.10);
    }}
    .header {{
      background:linear-gradient(135deg,#6c63ff,#8b5cf6);
      padding:32px 36px;
      color:#fff;
    }}
    .header h2 {{ margin:0 0 4px; font-size:22px; }}
    .header p  {{ margin:0; font-size:13px; opacity:.8; }}
    .body {{ padding:32px 36px; }}
    .field {{ margin-bottom:20px; }}
    .field label {{
      display:block;
      font-size:11px;
      font-weight:600;
      letter-spacing:.08em;
      text-transform:uppercase;
      color:#6c63ff;
      margin-bottom:4px;
    }}
    .field .value {{
      font-size:15px;
      color:#1a1a2e;
      line-height:1.5;
      border-left:3px solid #6c63ff;
      padding-left:12px;
      word-break:break-word;
    }}
    .message-box {{
      background:#f8f8ff;
      border:1px solid #e8e6ff;
      border-radius:10px;
      padding:16px;
      font-size:15px;
      color:#1a1a2e;
      line-height:1.7;
      white-space:pre-wrap;
      word-break:break-word;
    }}
    .divider {{ height:1px; background:#f0f0f8; margin:24px 0; }}
    .reply-btn {{
      display:inline-block;
      background:linear-gradient(135deg,#6c63ff,#8b5cf6);
      color:#fff;
      text-decoration:none;
      padding:12px 28px;
      border-radius:8px;
      font-size:14px;
      font-weight:600;
      margin-top:8px;
    }}
    .footer {{
      text-align:center;
      padding:20px 36px;
      background:#f8f8ff;
      font-size:12px;
      color:#9a9ab0;
    }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="card">
      <div class="header">
        <h2>📬 New Contact Message</h2>
        <p>Received on {now}</p>
      </div>
      <div class="body">
        <div class="field">
          <label>From</label>
          <div class="value">{sender_name}</div>
        </div>
        <div class="field">
          <label>Email</label>
          <div class="value">{sender_email}</div>
        </div>
        <div class="field">
          <label>Subject</label>
          <div class="value">{subject}</div>
        </div>
        <div class="divider"></div>
        <div class="field">
          <label>Message</label>
          <div class="message-box">{body}</div>
        </div>
        <a href="mailto:{sender_email}?subject=Re: {subject}" class="reply-btn">
          ↩ Reply to {sender_name}
        </a>
      </div>
      <div class="footer">
        This email was sent automatically from your website contact form at http://localhost:8000/contact
      </div>
    </div>
  </div>
</body>
</html>
"""

    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html,  "html"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        server.sendmail(config.GMAIL_ADDRESS, config.RECIPIENT_EMAIL, msg.as_string())


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  [*]  Contact Form Server")
    print("=" * 55)
    print(f"  Website : http://localhost:{config.PORT}/")
    print(f"  Contact : http://localhost:{config.PORT}/contact")
    print(f"  Gmail   : {config.GMAIL_ADDRESS}")
    print("=" * 55)
    print("  [!]  Make sure config.py has your Gmail + App Password!")
    print("=" * 55 + "\n")
    app.run(host=config.HOST, port=config.PORT, debug=False)
