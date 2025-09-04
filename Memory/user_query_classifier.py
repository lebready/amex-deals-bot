import google.generativeai as genai
import os
import pandas as pd
from datetime import datetime
from pathlib import Path
import json

api_key = os.getenv("GEMINI_API")
genai.configure(api_key=api_key)


def classify_user_query(user_id, query):
    """
    Finds the JSON file according to user_id, passes the JSON and query to Gemini, Gemini returns "more deals", "more details" or "irrelevant"
    """

    file_path = Path(f'chat_history/{user_id}.json')
    with file_path.open('r') as file:
        json_memory = json.load(file)

    prompt = f"""
    You are a text classifier. Below is conversation history in JSON format between a user (user) and a rewards assistant language model (response), which provides smart recommendations and rewards based on user and the deals they are eligible. The order of the messages can be determined by comparing their timestamp values, which are in ISO-8601 format.

    Conversation history: {json_memory}

    Latest user query: {query}

    Classify the latest query as follows:
    - 'more_deals' if the user wants to obtain more deals.
    - 'more_details' if the user wants more information about a deal provided by the language model.
    - 'irrelevant' if the user is asking something unrelated to rewards and deals.

    Classify the latest user query to the best of your knowledge by referring to the conversation history. If you are really unsure, then classify it as 'irrelevant'

    Your response must be only one of these words: 'more_deals', 'more_details', or 'irrelevant'.

    """

    model = genai.GenerativeModel("models/gemini-1.5-flash")
    response = model.generate_content(prompt)
    response = response.text 
    response = response.strip() # remove any leading or trailing whitespace, including newline character
    return response

