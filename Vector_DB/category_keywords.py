import google.generativeai as genai
from dotenv import load_dotenv
import os
import requests
import json
import re

load_dotenv()

def query(prompt):
    genai.configure(api_key=os.getenv("GEMINI_API"))
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text

def fetch_category_and_keywords(user_query):
    prompt_text = f"""
    You are a helpful assistant. Analyze the user’s request and classify their needs into one or more of the following categories:
    - Dining
    - Travel
    - Shopping
    - Lifestyle

    Also, generate relevant search keywords (maximum 3) for each category that could be used in a Vector Database.

    Return your response strictly in the following JSON format:
    {{
    "Categories": ["Category1", "Category2"],
    "Keywords": ["Keyword1", "Keyword2", "Keyword3"]
    }}

    User Request: {user_query}
    """
    
    gemini_response= query(prompt_text)
    cleaned_response = re.sub(r'```json\n|\n```', '', gemini_response).strip()
    parsed_json = json.loads(cleaned_response)
    return parsed_json


def fetch_follow_up_category_and_keywords(user_query, query_history):
    prompt_text = f"""
    You are a helpful assistant. Analyze the user’s request and classify their needs into one or more of the following categories:
    - Dining
    - Travel
    - Shopping
    - Lifestyle

    Also, generate relevant search keywords (maximum 3) for each category that could be used in a Vector Database.

    You may use the previous user queries as context to generate the appropriate categories and keywords:
    {query_history}

    Return your response strictly in the following JSON format:
    {{
    "Categories": ["Category1", "Category2"],
    "Keywords": ["Keyword1", "Keyword2", "Keyword3"]
    }}

    User Request: {user_query}
    """
    
    gemini_response= query(prompt_text)
    cleaned_response = re.sub(r'```json\n|\n```', '', gemini_response).strip()
    parsed_json = json.loads(cleaned_response)
    return parsed_json