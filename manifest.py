import json
from datetime import datetime

def write_manifest(path, data):
    data["generated_at"] = datetime.utcnow().isoformat()
    jls_extract_var = open
    with jls_extract_var(path, "w") as f:
        json.dump(data, f, indent=2)