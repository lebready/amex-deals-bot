from Collaborative_Filtering import user_behaviour as ub
from BERT_Classifier import bert_classifier as bc
from Vector_DB import category_keywords as ck
from transformers import DistilBertTokenizer
import torch
from Vector_DB.deals_retriever import get_deals
import pandas as pd
import ast
import LLM_Prompts.llm_to_user as lu
import sys
import os
import json
from datetime import datetime, timedelta
from Memory import llm_summarizer as summarize
from Memory import user_query_classifier as classifier
from Memory import follow_up_query_pipeline as follow_up
from Memory import historyfunctions as hf

#initialising BERT
device = torch.device('cpu')
model = bc.Classifier()
model.load_state_dict(torch.load('Bert_Classifier/bert_classifier.pt', map_location=device))
model = model.to(device)
tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')

#initialise preferences as this is reused for follow up queries
preferences={}

def main(user_id, chat_query):
    user_id = int(user_id)

    # Load and clean chat history
    hf.cleanup_chat_history(user_id)
    history = hf.load_chat_history(user_id)

    # Load user card info
    user_data = pd.read_csv('Transaction_data/user_cards.csv')
    user_cards = ast.literal_eval(user_data[user_data['user_id'] == user_id]['card_type'].iloc[0])
    user_cards = [x.capitalize() for x in user_cards]
    
    category_keywords = []
    deals = []
    
    if history == [] or len(history) == 0:

        # Classify query relevance
        relevance = bc.predict_sentiment(chat_query, model, tokenizer, device)
        
        if relevance == 'irrelevant':
            final_output = "It seems your query isn't relevant to our rewards search. Could you clarify or rephrase it?"
            return final_output
        
        preferences[user_id] = ub.get_user_preferences(1, ub.load_user_items_matrix(), ub.item_similarity(), ub.store_to_category())
        
        # Retrieve relevant deals
        try:
            category_keywords = ck.fetch_category_and_keywords(chat_query)
            deals = get_deals("Vector_DB/chroma_db_small", category_keywords, user_cards, 7)
        except Exception as e:
            pass
        
        # Generate final output and capture prompt
        final_output, used_prompt = lu.generate_with_gemini(chat_query, category_keywords, preferences[user_id], deals)

        #add to history
        history.append({
            "user": chat_query,
            "response": final_output,
            "response_summarised": summarize.summarize_llm_response(final_output, 5),
            "deals": deals,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        hf.save_chat_history(user_id, history)
        return final_output
    
    else: 
        #only add preferences if not alr in dictionary (eg: if session starts again before 30min)
        if user_id not in preferences:
            preferences[user_id] = ub.get_user_preferences(1, ub.load_user_items_matrix(), ub.item_similarity(), ub.store_to_category())

        # classify the follow-up query
        query_category = classifier.classify_user_query(user_id, chat_query)

        # generate various outputs based on the query category
        if query_category == 'more_deals':
            final_output, deals, used_prompt = follow_up.more_deals_pipeline(chat_query, user_cards, preferences[user_id], history)

        elif query_category == 'more_details':
            final_output, used_prompt = follow_up.more_details_pipeline(chat_query, user_cards, history)
            deals = [] # empty list as no deals are retrieved in this case

        elif query_category == 'irrelevant':
            final_output = "Your follow-up query seems irrelevant. Could you clarify or rephrase it?"
            return final_output
        
        #add to history
        history.append({
            "user": chat_query,
            "response": final_output,
            "response_summarised": summarize.summarize_llm_response(final_output, 5),
            "deals": deals,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        hf.save_chat_history(user_id, history)
        return final_output


if __name__ == "__main__":
    if len(sys.argv) > 2:
        user_id = sys.argv[1]
        chat_query = sys.argv[2]
        result = main(user_id, chat_query)
        print(result)
    else:
        print("Error: Missing arguments. Please provide both user_id and query.")
        sys.exit(1)