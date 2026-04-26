import mailbox
from pathlib import Path

def write_user(base_path, user, folders, messages):
    user_path = Path(base_path) / user
    user_path.mkdir(parents=True, exist_ok=True)

    stats = {}

    for folder in folders:
        folder_file = user_path / f"{folder.replace('/', '_')}.mbox"
        mbox = mailbox.mbox(folder_file)

        count = 0
        for msg in messages:
            mbox.add(msg)
            count += 1

        mbox.flush()
        mbox.close()

        stats[folder] = count

    return stats