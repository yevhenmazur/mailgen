CONFIG = {
    "users": 3,
    "messages_per_user": 200,
    "folders": ["INBOX", "Sent", "Archive/2024", "Archive/2023"],

    "probabilities": {
        "html": 0.4,
        "attachments": 0.2,
        "broken": 0.05,
        "duplicate_msgid": 0.05
    },

    "size_kb": {
        "min": 1,
        "max": 200
    },

    "threading": {
        "enabled": True,
        "thread_ratio": 0.35,
        "min_thread_len": 2,
        "max_thread_len": 8
    },

    "locales": ["en", "uk", "de", "fr"]
}