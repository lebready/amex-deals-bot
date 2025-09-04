import google.generativeai as genai
import os
import json
from dotenv import load_dotenv
import re
from pathlib import Path

# Explicitly point to the .env file in the Vector_DB folder
env_path = Path(__file__).parent.parent / "Vector_DB" / ".env"
load_dotenv(dotenv_path=env_path)

# Configure Gemini API
api_key = os.getenv("GEMINI_API")
genai.configure(api_key=api_key)

def extract_json(text):
    # This regex extracts content inside triple backticks optionally with a "json" tag on the first line.
    pattern = r"```(?:json)?\s*(\{.*\})\s*```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1)
    else:
        return text.strip()  # Fall back to the original text if no pattern match

def evaluate_response_with_gemini(user_query, prompt, llm_response):
    """
    Evaluate both query answering and prompt-response alignment in one call.
    
    Args:
        user_query (str): Original user query
        prompt (str): Prompt used for generation
        llm_response (str): Generated response
    
    Returns:
        dict: Contains 'answers_question' (Yes/No) and 'prompt_relevance_score' (1-10)
    """
    evaluation_prompt = f"""
    Evaluate this interaction holistically:

    [User Query]
    {user_query}

    [Generation Prompt]
    {prompt}

    [Generated Response]
    {llm_response}

    Tasks:
    1. Does the response directly address the user query? Answer ONLY "Yes" or "No"
    2. How well does the generation prompt align with the actual response? 
       Score 1-10 where:
       - 1 = Prompt completely unrelated to response
       - 10 = Response perfectly reflects prompt guidance

    Provide JSON output with keys:
    - "answers_question" (Yes/No)
    - "prompt_relevance_score" (1-10)
    """

    model = genai.GenerativeModel("models/gemini-1.5-flash")
    response = model.generate_content(evaluation_prompt)
    evaluation_data = extract_json(response.text)
    
    try:
        return json.loads(evaluation_data)
    except json.JSONDecodeError:
        return {"answers_question": "Error", "prompt_relevance_score": -1}
