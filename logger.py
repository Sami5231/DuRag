import os
import json
from datetime import datetime

def log_response(question, matched_chunks, answer):
    # Generate log file path by current date
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_dir = "history"
    log_file = f"log-{date_str}.jsonl"
    log_path = os.path.join(log_dir, log_file)

    # Create entry
    entry = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "answer": answer,
        "context": matched_chunks
    }

    # Ensure folder exists
    os.makedirs(log_dir, exist_ok=True)

    # Append to daily log file
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
