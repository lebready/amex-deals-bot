import chromadb
import pandas as pd

def populate_vectordb(filepath_deals, filepath_chromadb):

    with open(filepath_deals, 'r', encoding='utf-8', errors='replace') as file:
        # Read the file into a pandas DataFrame
        data = pd.read_csv(file)

    # Initialize a Chroma client
    client = chromadb.PersistentClient(path=filepath_chromadb)

    # Create a collection
    #client.delete_collection(name="rewards_offers") # if you want to reset the VectorDB
    collection = client.get_or_create_collection(name="rewards_offers_small")

    for idx, row in data.iterrows():
        description = row['Description']
        metadata = {
            'Store': row['Store'],
            'Offer Detail': row['Offer Detail'],
            'Link': row['Link'],
            'Category': row['Category'],
            'Eligible Cards': row['Eligible Cards']
        }

        collection.add(
            documents=[description],
            metadatas=[metadata],
            ids=[f"doc{idx}"]
        )

    if collection:
        # Retrieve all documents and count them
        all_documents = collection.get()
        num_documents = len(all_documents['documents'])
        print(f"Number of documents in the collection: {num_documents}")
    else:
        print("Collection 'rewards_offers_small' not found!")

    print("Data populated in VectorDB successfully.")


populate_vectordb("./deals_small.csv",
                  "./chroma_db" 
                  )