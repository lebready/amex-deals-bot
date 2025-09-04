import pandas as pd
import numpy as np
import pickle
from Collaborative_Filtering import categorytostore as cs


#loading user_items_matrix
def load_user_items_matrix():
    with open("Collaborative_Filtering/user_item_matrix.pkl", "rb") as f:
        loaded_df = pickle.load(f)
    return loaded_df

#loading item similarity matrix
def item_similarity():
    with open("Collaborative_Filtering/item_similarity_df.pkl", "rb") as f:
        loaded_df = pickle.load(f)
    return loaded_df

#predicting preferred stores for user 
def predict_for_user(user_id, user_item_matrix, item_similarity_df):
    visited_stores = user_item_matrix.loc[user_id]  # Get the user's visit data
    recommendations = {}

    for store in user_item_matrix.columns:
        if visited_stores[store] == 0:  # Only recommend stores the user hasn't visited
            weighted_sum = 0 #sum of similarity yracker
            similarity_sum = 0  #number of stores accounted for tracker
            for visited_store, visited in visited_stores.items():
                if visited == 1:
                    similarity = item_similarity_df[store][visited_store]
                    weighted_sum += similarity
                    similarity_sum += 1
            if similarity_sum > 0:
                recommendations[store] = weighted_sum / similarity_sum

    sorted_recommendations = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:10]
    return [store for store, _ in sorted_recommendations]

#retrieve category mappings 
def store_to_category():
    return {item: key for key, values in cs.cat2store.items() for item in values}

#group predictions by category
def predictions_categories(user_id, user_item_matrix, item_similarity_df, store_to_category):
    predictions=predict_for_user(user_id, user_item_matrix, item_similarity_df)
    predictions_d={}
    for x in predictions:
        cat=store_to_category[x]
        if store_to_category[x] not in predictions_d:
            predictions_d[cat]=[]
        predictions_d[cat].append(x)
    return predictions_d

#aggregate current user visits
def count_category_visits(user_id, store_to_category, user_item_matrix):
    # Get the row for the specified user_id
    user_row = user_item_matrix.loc[user_id]
    # Create a dictionary to store category counts
    category_count = {}
    # Iterate over the stores and check if visited (value = 1)
    for store, visited in user_row.items():
        if visited == 1:
            category = store_to_category.get(store)  # Get the corresponding category
            if category:
                # Update the count for the category
                category_count[category] = category_count.get(category, 0) + 1

    return category_count

#put previous functions together
def get_user_preferences(user_id, user_item_matrix, item_similarity_df, store_to_category):
    input=f""" 
    Here are the store categories and the unique stores the user visited in each: 
    {count_category_visits(user_id, store_to_category, user_item_matrix)}
    Here are the stores that the user has not visited yet, but is likely to enjoy, organised by category:
    {predictions_categories(user_id, user_item_matrix, item_similarity_df, store_to_category)}
    """    
    return input 


