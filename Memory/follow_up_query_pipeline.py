from Collaborative_Filtering import user_behaviour as ub
from Vector_DB import category_keywords as ck
from Vector_DB.deals_retriever import get_deals
import LLM_Prompts.llm_to_user as lu

def more_deals_pipeline(query, user_cards, store_preferences, history):
    """
    Excecutes the pipeline for generating more deals based on the user's query.

    Inputs:
    - query: The user's follow-up query.
    - user_cards: The cards held by the user.
    - store_preferences: The user's store preferences.
    - history: The history from the previous conversations, as a JSON

    Returns:
    - final_output: The generated response from the LLM.
    - deals: The deals retrieved from the VectorDB.
    """
    reversed_history = history[::-1]
    query_history = ""
    formatted_history = ""
    # Get the previous context as query-response pairs
    for entry in reversed_history:
        query_history += f"Query: {entry['user']}\n"
        formatted_history += f"Query: {entry['user']}\nSummarised response: {entry['response'].strip()}\n\n"

    # Get category and keywords from the query via LLM, based on previous queries
    category_keywords = ck.fetch_follow_up_category_and_keywords(query, query_history)
    
    # Obtain deals from VectorDB
    deals = get_deals("Vector_DB/chroma_db_small", category_keywords, user_cards, 7)
    
    # Generates final output, while ensuring no repetition of deals
    final_output, used_prompt = lu.generate_more_deals_with_gemini(query, category_keywords, user_cards, store_preferences, formatted_history, deals)
    
    return final_output, deals, used_prompt


def more_details_pipeline(query, user_cards, history):
    """
    Executes the pipeline for providing more details based on the user's query.

    Inputs:
    - query: The user's follow-up query.
    - user_cards: The cards held by the user.
    - history: The history from the previous conversations, as a JSON

    Returns:
    - final_output: The generated response from the LLM.
    """
    
    reversed_history = history[::-1]
    formatted_history = ""
    deal_history = []

    # Get the previous context as query-response pairs
    for entry in reversed_history:
        formatted_history += f"Query: {entry['user']}\nSummarised response: {entry['response'].strip()}\n\n"
    
    # Get the most recently retrieved deals
    for entry in reversed_history:
        if entry.get('deals') not in ([], None):
            deal_history = entry["deals"]
            break

    # Generates final output, using the most recently retrieved deals to provide more details for the user
    final_output, used_prompt = lu.generate_more_details_with_gemini(query, user_cards, formatted_history, deal_history)

    return final_output, used_prompt