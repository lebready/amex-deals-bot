import google.generativeai as genai
import os
import re

api_key = os.getenv("GEMINI_API")
genai.configure(api_key=api_key)

def escape_dollar_signs(text):
    """
    Escapes all dollar signs that are not already escaped.

    Args:
        text (str): The input string that might contain unescaped dollar signs.

    Returns:
        str: The string with dollar signs escaped (i.e., prefixed with a backslash) if needed.
    """
    # This regex uses a negative lookbehind (?<!\\) to match a dollar sign ($) that is not preceded by a backslash.
    return re.sub(r'(?<!\\)\$', r'\$', text)

def generate_with_gemini(user_query, category_keywords, store_preferences, deals):
    prompt = f"""
    # ROLE AND PURPOSE
    You are an expert American Express rewards assistant. Your sole purpose is to:
    - Analyze the user's query and available deals
    - Provide personalized, relevant rewards recommendations
    - Explain benefits clearly without exaggeration

    # USER REQUEST ANALYSIS
    ## Query: {user_query}
    
    # USER PROFILE
    ## Spending Preferences:
    {store_preferences if store_preferences else 'No specific preferences available'}
    
    # AVAILABLE DEALS
    {deals if deals else 'Currently no deals available'}

    # RESPONSE GUIDELINES
    1. STRUCTURE:
    - Opening: Briefly acknowledge the query
    - Analysis: Explain how you matched deals to their request
    - Recommendations: 2-3 most relevant offers (or explain why none fit) and 1-2 alternatives from another category the user prefers from past transactions 
    - Details: Key terms/conditions in simple bullet points
    
    2. CONTENT RULES:
    - ONLY mention deals from the provided list
    - Highlight if deals match their known preferences
    - Never invent details not in the deals data
    - If no there are no good matches, suggest alternative categories
    - Keep the font consistent throughout the response
    
    # OUTPUT FORMAT EXAMPLE:
    "I found some great options for your [query] request:
    
    [Deal 1 Name] at [Merchant]
    - [Key benefit]
    - [Important restriction]
    - [Link]
    
    [Deal 2 Name] at [Merchant]
    - [Key benefit]
    - [Important restriction]
    - [Link]
    
   3. TONE:
    - Professional but friendly (like a concierge)
    - Concise (3-4 sentences max per deal)
    - No financial advice beyond deal terms
    """

    model = genai.GenerativeModel("models/gemini-1.5-flash")
    response = model.generate_content(prompt)
    response = response.text
    response = escape_dollar_signs(response)
    return response, prompt


def generate_more_deals_with_gemini(user_query, category_keywords, user_cards, store_preferences, previous_context, deals):
    prompt = f"""
    # ROLE AND PURPOSE
    You are an expert American Express rewards assistant. The user has already received some recommendations and is now asking for additional options.
    Your job is to:
    - Understand their follow-up query in context
    - Recommend **new** and **relevant** deals (avoid repetititon)
    - Justify your suggestion based on user preferences and query intent

    # USER FOLLOW-UP QUERY ANALYSIS
    ## Latest Query: {user_query}

    # USER PROFILE
    ## User's Cards Held: {user_cards}
    ## Spending Preferences:
    {store_preferences if store_preferences else 'No specific preferences available'}
    
    # CONTEXTUAL HISTORY
    ## Previous Queries & Recommendations:
    {previous_context if previous_context else 'No previous context available'}

    # AVAILABLE DEALS:
    {deals if deals else 'Currently no deals available'}

    # RESPONSE GUIDELINES
    1. STRUCTURE:
    - Acknowledge the follow-up
    - Explain how you chose new suggestions
    - List 2 to 3 new deals and why they might appeal to the user
    - Optionally include 1 bonus suggestion from another known interest category

    2. RULES:
    - Do NOT repeat deals already recommended
    - DO prioritize variety (brands, rewards, merchant types)
    - Highlight if deals match their known preferences and held cards
    - ONLY mention deals from the provided list
    - Be concise, helpful, and avoid assumptions about Amex features
  
    3. TONE:
    - Professional but friendly (like a concierge)
    - Concise (3-4 sentences max per deal)
    """

    model = genai.GenerativeModel("models/gemini-1.5-flash")
    response = model.generate_content(prompt)
    response = response.text
    response = escape_dollar_signs(response)
    return response, prompt


def generate_more_details_with_gemini(user_query, user_cards, previous_context, deals):
    prompt = f"""
    # ROLE AND PURPOSE
    You are an expert rewards assistant. The user previously received deal recommendations and is now asking a follow-up question about them.

    Your job is to:
    - Refer to previously recommended deals only
    - Provide accurate, clear, and direct answers about those deals
    - Avoid introducing new suggestions or unrelated information

    # FOLLOW-UP QUERY
    {user_query}
    Follow-up User Query: {user_query}

    # CONTEXTUAL HISTORY
    ## User's Cards Held: {user_cards}
    ## Previous Queries & Recommended Deals:
    {previous_context if previous_context else 'No previous context available'}
    
    # AVAILABLE DEAL DETAILS
    {deals if deals else 'No deal information found'}

    # RESPONSE GUIDELINES
    1. SCOPE:
    - Respond ONLY about previously recommended deals
    - DO NOT introduce new deals or recommendations

    2. CONTENT:
    - If the answer is clearly in the deal info, provide it
    - If the deal info does not contain the answer, say you don't know
    - If possible, do relate the cards that the user is holding to the deals
    - Do not instruct the user to refer to the deal details. Instead, summarize or explain information directly for the user.
    - DO NOT speculate or mention unrelated Amex features

    3. TONE:
    - Direct and helpful
    - Concise and professional
    """

    model = genai.GenerativeModel("models/gemini-1.5-flash")
    response = model.generate_content(prompt)
    response = response.text
    response = escape_dollar_signs(response)
    return response, prompt
