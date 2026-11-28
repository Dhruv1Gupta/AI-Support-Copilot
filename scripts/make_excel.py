"""Builds data/Support_Knowledge_Base.xlsx (KB + test questions + how-to sheet)."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

KB = [
 ("Account & Access","Password Reset Policy","Users can reset their password anytime by clicking Forgot Password on the login page. A verification link valid for 15 minutes is sent to the registered email. Passwords need at least 10 characters with one uppercase letter, one number and one special character.","password, reset, login, forgot password, change password","2026-11-01","Active"),
 ("Account & Access","Two-Factor Authentication (2FA)","Two-factor authentication adds an extra security layer at sign-in. Enable it under Security Settings using an authenticator app such as Google Authenticator or SMS verification. Enterprise accounts require 2FA by default.","2fa, two-factor, authentication, otp, authenticator","2026-11-01","Active"),
 ("Account & Access","Single Sign-On (SSO)","SSO via SAML 2.0 and Google Workspace is available on the Enterprise plan. Admins configure it under Settings > Security > SSO and can enforce it for all members.","sso, saml, google login, single sign-on, okta","2026-11-02","Active"),
 ("Account & Access","Changing Account Email","To change your account email go to Profile > Account > Email. A confirmation link is sent to the new address and the change takes effect once you click it. Billing receipts move to the new email automatically.","change email, update email, new email address, profile","2026-11-02","Active"),
 ("Account & Access","Deleting Your Account","Account owners can delete their account under Settings > Danger Zone. Data is permanently removed after a 14-day grace period during which you can restore the account by logging in again.","delete account, close account, remove data, deactivate","2026-11-03","Active"),
 ("Billing & Plans","Subscription Tiers and Pricing","We offer three plans: Starter (free for up to 3 users), Pro ($19 per user per month with API access and priority support) and Enterprise (custom pricing with a dedicated account manager and a 99.9% uptime SLA).","pricing, plans, starter, pro, enterprise, subscription, cost, price","2026-11-05","Active"),
 ("Billing & Plans","Refund and Cancellation Policy","Monthly subscriptions can be cancelled anytime from the Billing dashboard and stay active until the end of the billing cycle. Full refunds are issued within 7 days of the first purchase if fewer than 100 API calls were used.","refund, cancel, cancellation, billing, money back","2026-11-05","Active"),
 ("Billing & Plans","Payment Methods","We accept Visa, Mastercard, American Express, UPI and net banking (India). Enterprise customers can pay by invoice with 30-day terms.","payment, credit card, upi, net banking, invoice payment, pay","2026-11-06","Active"),
 ("Billing & Plans","Invoices and GST Receipts","Invoices are emailed after every successful payment and can be downloaded from Billing > Invoices. Indian customers can add a GSTIN under Billing > Tax details to receive GST-compliant invoices.","invoice, gst, receipt, tax, gstin, download invoice","2026-11-06","Active"),
 ("Billing & Plans","Upgrading or Downgrading a Plan","You can switch plans anytime from Billing > Change plan. Upgrades apply immediately with prorated charges; downgrades take effect at the next billing date.","upgrade, downgrade, switch plan, change plan, prorated","2026-11-07","Active"),
 ("Billing & Plans","Free Trial","The Pro plan includes a 14-day free trial with no credit card required. At the end of the trial your workspace moves to the free Starter plan unless you subscribe.","trial, free trial, try pro, demo","2026-11-07","Active"),
 ("Technical Support","API Rate Limits","Pro accounts are limited to 120 API requests per minute per API key. When the limit is exceeded the server returns HTTP 429 Too Many Requests with a Retry-After header.","api, rate limit, 429, requests per minute, quota, throttling","2026-11-10","Active"),
 ("Technical Support","API Keys","Generate API keys under Settings > Developer > API Keys. Keys are shown only once, so store them securely. You can revoke or rotate a key at any time without affecting other keys.","api key, token, generate key, rotate key, revoke, developer","2026-11-10","Active"),
 ("Technical Support","Database Backup Schedule","Automated incremental backups run every 6 hours and full encrypted snapshots are taken daily at 02:00 UTC. Backups are retained for 30 days on Pro and 90 days on Enterprise.","backup, snapshot, recovery, restore, retention","2026-11-10","Active"),
 ("Technical Support","Service Status and Uptime","Live service status is published on our status page. Pro targets 99.5% monthly uptime and Enterprise is backed by a 99.9% SLA with service credits for breaches.","status, uptime, downtime, outage, sla","2026-11-11","Active"),
 ("Technical Support","Contacting Support","Support is available by chat and email 24x5. Pro customers get priority responses within 4 business hours and Enterprise customers get a dedicated Slack channel.","contact support, help, email support, response time, customer care","2026-11-11","Active"),
 ("Product Features","CSV and Excel Data Import","You can import CSV and XLSX files up to 50 MB. Column headers in the first row must match the target schema, without spaces or special characters.","import, csv, excel, xlsx, upload, schema, bulk upload","2026-11-15","Active"),
 ("Product Features","Data Export","Export any table to CSV, XLSX or JSON from the table menu. Full workspace exports are available to admins under Settings > Data > Export and are emailed as a download link valid for 48 hours.","export, download data, csv export, backup data, json","2026-11-15","Active"),
 ("Product Features","Webhook Notifications","Webhooks send real-time HTTP POST JSON payloads to your endpoint when events like user.created, payment.succeeded or ticket.resolved occur. Failed deliveries are retried up to 5 times with exponential backoff.","webhook, events, json, post, notifications, retry","2026-11-15","Active"),
 ("Product Features","Slack and Teams Integrations","Connect Slack or Microsoft Teams from Settings > Integrations to receive alerts and run slash commands. Pro and Enterprise plans support unlimited channels.","slack, teams, integration, alerts, slash command, microsoft teams","2026-11-16","Active"),
 ("Product Features","Mobile App","Our mobile apps are available for iOS and Android. Sign in with your normal credentials; push notifications can be configured under Profile > Notifications.","mobile app, ios, android, iphone, push notification","2026-11-16","Active"),
 ("Security & Compliance","Data Encryption Standards","All customer data is encrypted at rest with AES-256 and in transit with TLS 1.3. Encryption keys are rotated automatically every 90 days by a managed key management service.","encryption, aes-256, tls, security, data protection","2026-11-18","Active"),
 ("Security & Compliance","Compliance Certifications","We are SOC 2 Type II and ISO 27001 certified and GDPR compliant. Reports are available to Enterprise customers under NDA.","soc 2, iso 27001, gdpr, compliance, certification, audit","2026-11-18","Active"),
 ("Security & Compliance","Data Residency","Enterprise customers can choose where data is stored: India (Mumbai), EU (Frankfurt) or US (Virginia). Region cannot be changed after workspace creation without a migration request.","data residency, region, data location, mumbai, frankfurt, gdpr","2026-11-19","Active"),
 ("HR & Onboarding","Remote Work Guidelines","Hybrid and remote employees must be available during core hours from 10:30 AM to 4:30 PM IST. Daily standup is at 10:45 AM on video call and status updates are logged in the team tracker.","remote work, hybrid, core hours, standup, work from home, wfh","2026-11-12","Active"),
 ("HR & Onboarding","Annual Leave and Sick Leave","Full-time employees get 18 days of paid annual leave and 10 days of sick leave per calendar year. Requests of 3 or more consecutive days must be submitted a week ahead on the HR portal.","leave, pto, vacation, sick leave, holiday, time off","2026-11-12","Active"),
 ("HR & Onboarding","Expense Reimbursement","Submit expense claims with receipts on the HR portal within 30 days. Approved claims are reimbursed in the next monthly payroll cycle.","expense, reimbursement, claim, receipts, travel expense","2026-11-13","Active"),
 ("HR & Onboarding","New Joiner Onboarding","New joiners receive laptop and access credentials before day one. Week one includes an orientation session, security training and a buddy assigned from the team.","onboarding, new joiner, orientation, first day, laptop, buddy","2026-11-13","Active"),
 ("Troubleshooting","Fixing Connection Timeout Errors","Connection timeouts usually occur when firewall rules block outbound traffic on port 3306 or when the database host IP is not whitelisted. Verify security groups and enable connection pooling.","timeout, connection error, port 3306, firewall, mysql, whitelist","2026-11-20","Draft"),
]

TESTS = [
 ("How do I reset my password?", 1), ("I forgot my login password", 1),
 ("how to turn on 2fa", 2), ("do you support SAML single sign on?", 3),
 ("how can I update my email address", 4), ("I want to delete my account", 5),
 ("what does the Pro plan cost", 6), ("can I get a refund?", 7),
 ("do you accept UPI payments", 8), ("where do I download my GST invoice", 9),
 ("how do I downgrade my plan", 10), ("is there a free trial", 11),
 ("what is the API rate limit", 12), ("how do I generate an API key", 13),
 ("how often are backups taken", 14), ("what is your uptime SLA", 15),
 ("how do I contact support", 16), ("max file size for csv import", 17),
 ("can I export my data to json", 18), ("how do webhooks retry", 19),
 ("does it integrate with Slack", 20), ("is there an android app", 21),
 ("what encryption do you use", 22), ("are you SOC 2 certified", 23),
 ("where is my data stored", 24), ("what are the core working hours", 25),
 ("how many sick leaves do I get", 26), ("how do I claim travel expenses", 27),
 ("what happens in the first week for new joiners", 28),
]

def build(path):
    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor="1F3864")
    hdr_font = Font(name="Arial", bold=True, color="FFFFFF")
    body = Font(name="Arial", size=10)

    ws = wb.active; ws.title = "Knowledge_Base"
    ws.append(["id","category","topic","content_text","keywords","last_updated","status"])
    for i, r in enumerate(KB, 1):
        ws.append([i, *r])
    widths = [6, 22, 34, 90, 50, 14, 10]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows():
        for c in row:
            c.font = hdr_font if c.row == 1 else body
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.row == 1: c.fill = hdr_fill
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions

    wt = wb.create_sheet("Test_Questions")
    wt.append(["question", "expected_kb_id"])
    for q, i in TESTS: wt.append([q, i])
    wt.column_dimensions["A"].width = 55; wt.column_dimensions["B"].width = 16
    for row in wt.iter_rows():
        for c in row:
            c.font = hdr_font if c.row == 1 else body
            if c.row == 1: c.fill = hdr_fill

    wr = wb.create_sheet("README")
    lines = [
        "HOW TO EDIT THIS KNOWLEDGE BASE",
        "1. Edit only the 'Knowledge_Base' sheet. Required columns: topic, content_text.",
        "2. status = Active rows are searchable; Draft/Inactive rows are ignored by the chatbot.",
        "3. keywords: comma separated phrases customers actually type (they boost search ranking).",
        "4. Save, then in the app open Admin > Upload Excel, or run: python scripts/load_excel.py",
        "5. 'Test_Questions' is used by tests/evaluate.py to measure answer accuracy.",
        "Note: the company 'NimbusDesk' and all policies here are fictional sample data.",
    ]
    for l in lines: wr.append([l])
    wr.column_dimensions["A"].width = 110
    for row in wr.iter_rows():
        for c in row: c.font = Font(name="Arial", size=10, bold=(c.row == 1))
    wb.save(path)

if __name__ == "__main__":
    build("data/Support_Knowledge_Base.xlsx")
    print("written", len(KB), "KB rows,", len(TESTS), "test questions")
