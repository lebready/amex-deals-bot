# DSA4265_RewardsChatbot

## About the Project

This project is a chatbot designed for American Express cardholders to discover and claim personalized deals and rewards using their membership rewards points. It generates tailored recommendations by combining:

- **User query** (e.g., “What dining deals do I have?”)  
- **Past spending preferences** (from saved user behavior)  
- **Current available offers**
- **Chat history context** (to handle follow-up questions)

The result is a seamless conversational experience that helps cardholders maximize the value of their points.  

## File Directory

1. **BERT_Classifier**
- `DistilBERT_training_validation.ipynb`
    - Notebook used to finetune DistilBERT and run validation.

- `bert_classifier.pt`
    - Saved model architecture and weights from training.
    - Loaded by `backend_pipeline.py`.

- `bert_classifier.py`
    - Defines the `Classifier` class for DistilBERT.  
    - Implements `predict_sentiment()` function to mark a query as relevant or irrelevant.  
    - Imported by `backend_pipeline.py` for inference.

- `training_augmented_queries.csv`
    - Training dataset used to finetune DistilBERT.
    - Contains 6,476 rows of data.
    - For `relevant` labels, the possible categories are `Dining`, `Lifestyle`, `Shopping`, `Travel`, `General` and `Uncategorized`. For `irrelevant` labels, the possible categories are `Amex Related` and `General`.

- `validation_augmented_queries.csv`
    - Validation dataset used to evaluate DistilBERT.
    - Contains 201 rows of data.

2. **Collaborative_Filtering**
- `categorytostore.py`  
    - Contains stores for each of the four categories: Dining, Lifestyle, Shopping, and Travel.  
    - Imported by `user_behaviour.py`.

- `collaborativefiltering.ipynb`  
    - Notebook to implement and validate the collaborative filtering pipeline.
    - Populates `item_similarity_df.pkl`  and `user_item_matrix.pkl` 

- `item_similarity_df.pkl`  
    - Pickled dataframe of cosine similarity scores between stores.  
    - Loaded by `user_behaviour.py`.

- `user_behaviour.py`  
    - Implements functions to return the 10 most similar unvisited stores for a given user.  
    - Main function is `get_user_preferences()`, with additional helper functions.  
    - Imported by `Memory/follow_up_query_pipeline.py` and `backend_pipeline.py`.

- `user_item_matrix.pkl`  
    - Pickled user–item interaction matrix (rows = `user_id`, columns = store) (0 = not visited, 1 = visited).  
    - Loaded by `user_behaviour.py`.

3. **LLM_Prompts**
- `evaluation_log.json`
    - JSON log capturing `user_id`, `query`, `prompt_used`, `response`, `evaluation`, and `timestamp` for each generated response.

- `llm_evaluation.py`
    - The main function, `evaluate_response_with_gemini()` uses LLM as a judge to determine if the response generated directly addresses the user query and  generation prompt aligns with the actual system’s response.

- `llm_to_user.py`
    - The function, `generate_with_gemini()`, generates the response for the user's first query. This function is imported directly by `backend_pipeline.py`
    - The function, `generate_more_deals_with_gemini()`, generates a follow-up response when the user asks for additional deals. This function is imported by `Memory/follow_up_query_pipeline.py`.
    - The function, `generate_more_details_with_gemini()`, generates a follow-up response when the user requests clarification/more details about previously recommended deals. This function is imported by `Memory/follow_up_query_pipeline.py`.

4. **Memory**
- `clearhistory.py`
    - Deletes the history in all JSON files in the `chat_history` folder older than 60 minutes.

- `follow_up_query_pipeline.py`
    - The function, `more_deals_pipeline()`, executes the pipeline for generating more deals based on the user's follow-up query. 
    - The function, `more_details_pipeline()`, executes the pipeline for providing more details based on the user's follow-up query.
    - Imported by `backend_pipeline.py`.

- `historyfunctions.py`
    - The function, `load_chat_history()`, loads the file `chat_history/{user_id}.json`.
    - The function, `save_chat_history()`, saves the history in the file `chat_history/{user_id}.json`.
    - The function, `cleanup_chat_history()` removes chat history older than 60 minutes in the file `chat_history/{user_id}.json`.
    - All 3 functions are imported by `backend_pipeline.py`

- `llm_summarizer.py`
    - The function, `summarize_llm_response()`, summarizes the LLM response to capture the key points and essential details.
    - Imported by `backend_pipeline.py`

- `user_query_classifier.py`
    - The function `classify_user_query`, reads the file `chat_history/{user_id}.json` and using this information, classifies the latest user_query as either `more_deals`, `more_details` or `irrelevant`.
    - Imported by `backend_pipeline.py`


5. **Transaction_data**
- `categorytostore.py`
    - Contains stores for each of the 4 categories: Dining, Lifestyle, Shopping, and Travel.

- `data.ipynb`
    - Creates card details, which is saved as `user_cards.csv`.
    - Creates transaction data, which is saved as `user_transactions.csv`.

- `data_1.csv`
    - Contains credit and debit card information.
    - Loaded by `data.ipynb`.

- `stores.csv`
    - Contains `Title / Store Name` and their `Category`.

- `user_cards.csv`
    - Contains the `user_id`, `card_type` and `card_num`.

- `user_transaction.csv`
    - Contains the `transaction_id`, `user_id` and `store`.

6. **Vector_DB**
- `chroma_db_small`
    - Contains the populated ChromaDB.

- `.env`
    - To store your Gemini API key.

- `category_keywords.py`
    - The function, `fetch_category_and_keywords()`, returns the appropriate categories and keywords based on a user's first query and is imported by `backend.py`.
    - The function, `fetch_follow_up_category_and_keywords()`, returns the appropriate categories and keywords based on a user's follow up queries and is imported by `Memory/follow_up_query_pipeline.py`. It uses chat history as context.

- `category_keywords_evaluation.py`
    - This file evaluates how well the the Gemini LLM performs as a categories and keywords classifier.

- `deals_retriever.py`
    - The main function, `get_deals()`, retrieves relevant deals from the ChromaDB based on user's cards, categories and keywords. It also ensures that at least one deal is returned for each category.  
    - Imported by `backend.py` and `Memory/follow_up_query_pipeline.py`.

- `deals_small.csv`
    - Contains the `Store`, `Offer Detail`, `Description`, `Terms`, `Link`, `Category` and `Eligible Cards`.

- `populate_vectordb.py`
    - Populates the ChromaDB with deals from `deals_small.csv`

- `vectorDB_evaluation.ipynb`
    - This notebook evaluates how well the ChromaDB performs as a retriever.

7. **chat_history**
- Contains the history of a chat between a user and the LLM. It is saved in the file `{user_id}.json`. Each unique user_id will have their own JSON file.

8. `amex_logo.png`
- The American Express logo

9. `backend_pipeline.py`
- Coordinates the backend logic by importing core functions from all modules and routing first‑time queries versus follow‑up queries through their respective pipelines. 

10. `frontend_streamlit.py`
- Streamlit frontend for the application, defining the UI layout and interactions to power the chatbot interface.



## Using the Application

1. Ensure you are in the directory `DSA4265_RewardsChatbot/`.

2. Run the code `streamlit run frontend_streamlit.py`.

3. You should be able to view the Streamlit app in your browser at the Local URL provided.
