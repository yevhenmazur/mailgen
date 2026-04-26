# Mailgen - Synthetic Mailbox Dataset Generator

## What is this?

**Mailgen** is a lightweight tool for generating synthetic email datasets that resemble real-world mailboxes.
It creates structured mail data (MBOX files) with realistic content, metadata, and common edge cases such as:

* multi-language emails (EN / DE / FR / UA)
* threaded conversations (In-Reply-To / References)
* attachments
* HTML + plain text bodies
* duplicate Message-IDs
* partially broken messages

Each dataset includes a **manifest file** describing what was generated, making it suitable for controlled testing and validation.

---

## What is it for?

This tool is designed for:

* testing email ingestion pipelines
* validating mail server behavior (e.g. MDaemon compatibility)
* preparing datasets for migration testing 
* generating reproducible “dirty” mailboxes with controlled complexity

It is **not** intended to simulate full production environments, but to quickly produce meaningful test data.

---

## How to run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 2. Run the generator

```bash
python run.py
```

---

### 3. Output

After execution, a `dataset/` directory will be created:

```
dataset/
  manifest.json
  user1/
    INBOX.mbox
    Sent.mbox
    Archive_2024.mbox
  user2/
    ...
```

---

## Configuration

All generation parameters are defined in `config.py`.

Key options:

```python
CONFIG = {
    "users": 3,
    "messages_per_user": 200,

    "probabilities": {
        "html": 0.4,
        "attachments": 0.2,
        "broken": 0.05,
        "duplicate_msgid": 0.05
    },

    "threading": {
        "enabled": True,
        "thread_ratio": 0.35,
        "min_thread_len": 2,
        "max_thread_len": 8
    },

    "locales": ["en", "uk", "de", "fr"]
}
```

Adjust these values to control dataset complexity and behavior.

---

## Notes

* Output format is **MBOX** (compatible with most mail systems)
* Text content is synthetic but structured to resemble real communication
* Unicode is fully supported (e.g. ä, ö, ü, é, ç, кирилиця)
* Dataset generation is **non-deterministic** unless a random seed is added

---

## Limitations

Current version does not yet include:

* IMAP flags (read/unread, starred)
* fully realistic MIME corruption
* timezone diversity
* large-scale datasets (GB-level)


---


This tool is a foundation for building controlled, reproducible email test datasets - not a finished testing framework.
