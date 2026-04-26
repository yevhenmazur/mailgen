import random
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from faker import Faker
import lorem

FAKERS = {
    "en": Faker("en_US"),
    "uk": Faker("uk_UA"),
    "de": Faker("de_DE"),
    "fr": Faker("fr_FR"),
}

LOCALIZED_PHRASES = {
    "en": ["Hello,", "Please review the attached files.", "Best regards,"],
    "uk": ["Привіт,", "Перевір, будь ласка, вкладення.", "З повагою,"],
    "de": ["Hallo,", "Bitte prüfen Sie die angehängten Dateien.", "Mit freundlichen Grüßen,"],
    "fr": ["Bonjour,", "Veuillez vérifier les pièces jointes.", "Cordialement,"],
}

PROJECTS = [
    "Atlas Migration",
    "MDaemon Cleanup",
    "Archivierung Überprüfung",
    "Facturation Client",
    "Інфраструктура",
    "Portail Client",
]

SUBJECT_TEMPLATES = [
    "{prefix} Invoice #{num} for {company}",
    "{prefix} Project update — {project}",
    "{prefix} Звіт за тиждень: {project}",
    "{prefix} Rapport mensuel — {company}",
    "{prefix} Prüfung der Anhänge — {project}",
    "{prefix} Réunion: {project}",
]

ATTACHMENT_NAMES = [
    "invoice_{num}.pdf",
    "rapport_{num}.xlsx",
    "vertrag_{num}.docx",
    "prüfung_{num}.pdf",
    "facture_{num}.pdf",
    "звіт_{num}.xlsx",
]

def pick_locale(cfg):
    return random.choice(cfg.get("locales", ["en"]))

def faker_for(locale):
    return FAKERS.get(locale, FAKERS["en"])

def make_subject(locale, is_reply=False):
    fake = faker_for(locale)
    prefix = "Re:" if is_reply else random.choice(["", "Re:", "Fwd:", "[External]"]).strip()

    return random.choice(SUBJECT_TEMPLATES).format(
        prefix=prefix,
        num=random.randint(1000, 9999),
        company=fake.company(),
        project=random.choice(PROJECTS),
    ).strip()

def make_plain_body(locale, reply_depth=0):
    fake = faker_for(locale)
    phrases = LOCALIZED_PHRASES.get(locale, LOCALIZED_PHRASES["en"])

    body = [
        phrases[0],
        "",
        lorem.paragraph(),
        "",
        random.choice(phrases),
        f"Company: {fake.company()}",
        f"Contact: {fake.email()}",
        f"Phone: {fake.phone_number()}",
        "",
        lorem.paragraph(),
        "",
        phrases[-1],
        fake.name(),
    ]

    if reply_depth:
        body.append("")
        body.append(f"--- Previous message #{reply_depth} ---")
        body.append(lorem.paragraph())

    return "\n".join(body)

def make_html_body(subject, locale):
    fake = faker_for(locale)

    return f"""
<html>
  <body>
    <h2>{subject}</h2>
    <p>{lorem.paragraph()}</p>
    <p><b>Company:</b> {fake.company()}</p>
    <p><b>Contact:</b> {fake.email()}</p>
    <p>Ä Ö Ü ß é è ê ç à î ô Привіт</p>
  </body>
</html>
"""

def make_attachment_bytes(size_kb):
    return lorem.paragraph().encode("utf-8") * max(1, size_kb * 4)

def make_message(cfg, msgid_pool, thread_ctx=None):
    locale = pick_locale(cfg)
    fake = faker_for(locale)

    is_reply = thread_ctx is not None
    reply_depth = thread_ctx["depth"] if thread_ctx else 0

    msg = EmailMessage()

    subject = thread_ctx["subject"] if is_reply else make_subject(locale)

    if is_reply and not subject.lower().startswith("re:"):
        subject = "Re: " + subject

    msg["From"] = f"{fake.name()} <{fake.email()}>"
    msg["To"] = f"{fake.name()} <{fake.email()}>"
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)

    mid = make_msgid(domain="test.local")
    msg["Message-ID"] = mid
    msgid_pool.append(mid)

    if thread_ctx:
        parent_id = thread_ctx["parent_message_id"]
        references = thread_ctx["references"] + [parent_id]

        msg["In-Reply-To"] = parent_id
        msg["References"] = " ".join(references)

    plain_body = make_plain_body(locale, reply_depth)

    if random.random() < cfg["probabilities"]["html"]:
        msg.set_content(plain_body, charset="utf-8")
        msg.add_alternative(make_html_body(subject, locale), subtype="html", charset="utf-8")
    else:
        msg.set_content(plain_body, charset="utf-8")

    if random.random() < cfg["probabilities"]["attachments"]:
        num = random.randint(1000, 9999)
        filename = random.choice(ATTACHMENT_NAMES).format(num=num)
        size_kb = random.randint(cfg["size_kb"]["min"], cfg["size_kb"]["max"])

        msg.add_attachment(
            make_attachment_bytes(size_kb),
            maintype="application",
            subtype="octet-stream",
            filename=filename,
        )

    if random.random() < cfg["probabilities"]["broken"]:
        if "Date" in msg:
            del msg["Date"]

    return msg

def make_thread(cfg, msgid_pool):
    thread_len = random.randint(
        cfg["threading"]["min_thread_len"],
        cfg["threading"]["max_thread_len"],
    )

    locale = pick_locale(cfg)
    subject = make_subject(locale)

    messages = []

    root = make_message(cfg, msgid_pool, thread_ctx=None)
    root.replace_header("Subject", subject)
    messages.append(root)

    references = []
    parent_id = root["Message-ID"]

    for depth in range(1, thread_len):
        msg = make_message(
            cfg,
            msgid_pool,
            thread_ctx={
                "subject": subject,
                "parent_message_id": parent_id,
                "references": references,
                "depth": depth,
            }
        )

        messages.append(msg)
        references = references + [parent_id]
        parent_id = msg["Message-ID"]

    return messages