# AI Email Automation System
# Uses OpenAI GPT to draft, classify, and send emails automatically

import openai
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Configuration
openai.api_key = "YOUR_OPENAI_API_KEY"  # Replace with your key

# ============================================================
# 1. EMAIL CLASSIFIER
# ============================================================
def classify_email(email_body: str) -> dict:
    """Classify incoming email by category and priority."""
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are an email classifier. Return JSON with keys: category (support/sales/spam/personal/urgent), priority (high/medium/low), summary (one line)."},
            {"role": "user", "content": f"Classify this email:\n{email_body}"}
        ],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)


# ============================================================
# 2. EMAIL DRAFTER
# ============================================================
def draft_reply(original_email: str, tone: str = "professional") -> str:
    """Auto-draft a reply to an email."""
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"You are an email assistant. Draft a {tone} reply to the following email. Be concise and helpful."},
            {"role": "user", "content": original_email}
        ]
    )
    return response.choices[0].message.content


# ============================================================
# 3. EMAIL SENDER
# ============================================================
def send_email(to: str, subject: str, body: str,
               smtp_server: str = "smtp.gmail.com",
               smtp_port: int = 587,
               sender_email: str = "your@gmail.com",
               password: str = "YOUR_APP_PASSWORD") -> bool:
    """Send an email via SMTP."""
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, to, msg.as_string())
    return True


# ============================================================
# 4. FULL PIPELINE
# ============================================================
def process_email(email_body: str, sender: str) -> dict:
    """Full pipeline: classify → draft reply → (optionally send)."""
    print(f"\n{'='*60}")
    print(f"Processing email from: {sender}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # Step 1: Classify
    classification = classify_email(email_body)
    print(f"\n[CLASSIFICATION]")
    print(f"  Category : {classification['category']}")
    print(f"  Priority : {classification['priority']}")
    print(f"  Summary  : {classification['summary']}")

    # Step 2: Draft reply
    tone = "urgent" if classification['priority'] == "high" else "professional"
    reply = draft_reply(email_body, tone=tone)
    print(f"\n[DRAFTED REPLY]")
    print(reply)

    return {
        "classification": classification,
        "drafted_reply": reply,
        "processed_at": datetime.now().isoformat()
    }


# ============================================================
# DEMO OUTPUT (without API key - simulated)
# ============================================================
if __name__ == "__main__":
    sample_emails = [
        {
            "sender": "client@example.com",
            "body": "Hi, I'm having trouble with my subscription. It keeps showing expired even though I paid last week. Please help urgently!"
        },
        {
            "sender": "newsletter@promo.com",
            "body": "Congratulations! You've won a FREE iPhone. Click here to claim your prize now!!!"
        },
        {
            "sender": "hr@company.com",
            "body": "Hi, we'd like to schedule an interview for the Software Engineer position. Are you available this Thursday at 2 PM?"
        }
    ]

    print("AI EMAIL AUTOMATION SYSTEM - DEMO")
    print("====================================\n")

    # Simulated output (replace with actual API calls)
    demo_results = [
        {
            "email": sample_emails[0],
            "classification": {"category": "support", "priority": "high", "summary": "Subscription payment issue - needs urgent resolution"},
            "drafted_reply": "Dear Customer,\n\nThank you for reaching out. I sincerely apologize for the inconvenience. I've escalated your case to our billing team and you should receive a resolution within 2 hours.\n\nBest regards,\nSupport Team"
        },
        {
            "email": sample_emails[1],
            "classification": {"category": "spam", "priority": "low", "summary": "Phishing/spam email claiming prize"},
            "drafted_reply": "[SPAM - No reply needed. Email flagged and moved to spam folder.]"
        },
        {
            "email": sample_emails[2],
            "classification": {"category": "personal", "priority": "high", "summary": "Interview invitation for Software Engineer role"},
            "drafted_reply": "Dear HR Team,\n\nThank you for the interview invitation! Yes, I am available this Thursday at 2 PM. Looking forward to the conversation.\n\nBest regards,\nMohan"
        }
    ]

    for i, result in enumerate(demo_results, 1):
        print(f"\n{'='*60}")
        print(f"EMAIL #{i} from: {result['email']['sender']}")
        print(f"{'='*60}")
        print(f"Body: {result['email']['body'][:80]}...")
        print(f"\n[CLASSIFICATION OUTPUT]")
        print(f"  Category : {result['classification']['category']}")
        print(f"  Priority : {result['classification']['priority']}")
        print(f"  Summary  : {result['classification']['summary']}")
        print(f"\n[DRAFTED REPLY OUTPUT]")
        print(result['drafted_reply'])
        print()

    print("\n=====================================")
    print("SUMMARY: Processed 3 emails")
    print("  - 1 Support (High Priority) - Reply drafted")
    print("  - 1 Spam (Low Priority)     - Flagged & ignored")
    print("  - 1 Personal (High Priority)- Reply drafted")
    print("=====================================")
