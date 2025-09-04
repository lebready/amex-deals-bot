import sys
import os
import json
from datetime import datetime, timedelta

#function to load user history
def load_chat_history(user_id):
    history_path = f"chat_history/{user_id}.json"
    if os.path.exists(history_path):
        with open(history_path, 'r') as f:
            return json.load(f)
    return []

#function to amend chat history 
def save_chat_history(user_id, history):
    os.makedirs("chat_history", exist_ok=True)
    with open(f"chat_history/{user_id}.json", 'w') as f:
        json.dump(history, f, indent=2)

#function to purge chat history older than 60 minutes for a specific user
def cleanup_chat_history(user_id, expiry_minutes=60):
    history_path = f"chat_history/{user_id}.json"
    if not os.path.exists(history_path):
        return

    with open(history_path, 'r') as f:
        history = json.load(f)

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

    save_chat_history(user_id, cleaned_history)