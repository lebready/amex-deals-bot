import os
import json
from datetime import datetime, timedelta

#this script will be scheduled. Upon running, it will clear all historical chats older than 60 minutes. 

#function to cleanup a specific file 
def cleanup_user_file(filepath, expiry_minutes=60):
    try:
        with open(filepath, 'r') as f:
            history = json.load(f)
    except Exception as e:
        print(f"Failed to read {filepath}: {e}")
        return

    now = datetime.utcnow()
    cleaned_history = []

    for item in history:
        timestamp_str = item.get("timestamp")
        if timestamp_str:
            try:
                timestamp = datetime.fromisoformat(timestamp_str)
                if now - timestamp <= timedelta(minutes=expiry_minutes):
                    cleaned_history.append(item)
            except ValueError:
                cleaned_history.append(item)
        else:
            cleaned_history.append(item)

    # Overwrite the file with cleaned history
    with open(filepath, 'w') as f:
        json.dump(cleaned_history, f, indent=2)
    print(f"Cleaned {filepath}: {len(history)} -> {len(cleaned_history)} entries")

#function to do this for all history json files
def main():
    folder = "chat_history"
    if not os.path.exists(folder):
        print("No chat_history folder found.")
        return

    for filename in os.listdir(folder):
        if filename.endswith(".json"):
            filepath = os.path.join(folder, filename)
            cleanup_user_file(filepath)

if __name__ == "__main__":
    main()
