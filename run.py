import random
from config import CONFIG
from generator import make_message, make_thread
from writer import write_user
from manifest import write_manifest

BASE = "dataset"

def main():

    manifest = {
        "config": CONFIG,
        "users": [],
        "totals": {
            "messages": 0
        }
    }

    msgid_pool = []

    for u in range(CONFIG["users"]):
        user = f"user{u+1}"
        # messages = []

        # for _ in range(CONFIG["messages_per_user"]):
        #     msg = make_message(CONFIG, msgid_pool)
        #     messages.append(msg)

        messages = []

        while len(messages) < CONFIG["messages_per_user"]:
            if (
                CONFIG.get("threading", {}).get("enabled")
                and random.random() < CONFIG["threading"]["thread_ratio"]
            ):
                messages.extend(make_thread(CONFIG, msgid_pool))
            else:
                messages.append(make_message(CONFIG, msgid_pool))

        messages = messages[:CONFIG["messages_per_user"]]

        stats = write_user(BASE, user, CONFIG["folders"], messages)

        manifest["users"].append({
            "name": user,
            "folders": stats
        })

        manifest["totals"]["messages"] += sum(stats.values())

    write_manifest(f"{BASE}/manifest.json", manifest)

if __name__ == "__main__":
    main()