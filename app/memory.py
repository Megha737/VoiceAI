import json
import os
from datetime import datetime

MEMORY_FILE = "app/conversation_history.json"

def save_to_memory(report):
    # Add a timestamp so we know WHEN this happened
    report["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    history = []
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            try:
                history = json.load(f)
            except:
                history = []

    history.append(report)
    
    with open(MEMORY_FILE, "w") as f:
        json.dump(history, f, indent=4)
    
    print(f"💾 Memory Updated: Report saved to {MEMORY_FILE}")