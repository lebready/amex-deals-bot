from category_keywords import fetch_category_and_keywords

test_prompts = [
    "Help me plan a date night using my Amex Gold card benefits.",
    "I want to book a weekend trip using Amex rewards, are there any travel or hotel offers I can use?",
    "Where can I eat out with Amex dining rewards this weekend?",
    "Find me the best cashback stores using my Amex Everyday card. I want to shop for clothes.",
    "I want to buy a birthday gift and earn maximum points. What kind of stores should I look for?",
    "Are there any Amex lounge access benefits I can use during my layover at JFK?",
    "I need to rent a car and get Amex discounts. What are my options?",
    "Suggest lifestyle offers on my Platinum card — I want to book a spa day.",
    "Can you find eco-conscious brands or services I can support with my Amex?",
    "Are there any fitness class discounts with Amex lifestyle benefits?",
    "Any discounts for online learning platforms or courses using my card?",
    "Can I use Amex points for tech gadgets or electronics? What are the best redemption options?",
    "I want less romantic options",
    "Give me more",
    "Zsdjkfnkasjdbf",
]

manual_responses = [
    {"Categories": ["Dining", "Lifestyle"], "Keywords": ["date night", "Amex Gold", "dining offers"]},
    {"Categories": ["Travel"], "Keywords": ["weekend trip", "hotel offers", "Amex rewards"]},
    {"Categories": ["Dining"], "Keywords": ["dining rewards", "eat out", "weekend"]},
    {"Categories": ["Shopping"], "Keywords": ["cashback stores", "Amex Everyday", "clothing"]},
    {"Categories": ["Shopping"], "Keywords": ["birthday gift", "maximum points", "gift stores"]},
    {"Categories": ["Travel"], "Keywords": ["lounge access", "layover", "JFK"]},
    {"Categories": ["Travel"], "Keywords": ["car rental", "Amex discounts", "travel benefits"]},
    {"Categories": ["Lifestyle"], "Keywords": ["spa day", "Platinum card", "lifestyle offers"]},
    {"Categories": ["Lifestyle", "Shopping"], "Keywords": ["eco-conscious", "sustainable brands", "Amex support"]},
    {"Categories": ["Lifestyle"], "Keywords": ["fitness classes", "lifestyle benefits", "discounts"]},
    {"Categories": ["Lifestyle"], "Keywords": ["online learning", "courses", "discounts"]},
    {"Categories": ["Shopping"], "Keywords": ["tech gadgets", "electronics", "points redemption"]},
    {"Categories": ["Lifestyle", "Dining"], "Keywords": ["non-romantic", "alternative options", "date ideas"]},
    {"Categories": [], "Keywords": []},
    {"Categories": [], "Keywords": []}
]

###### CATEGORIES EVALUATION ######

from sklearn.metrics import jaccard_score
from sklearn.preprocessing import MultiLabelBinarizer

if __name__ == "__main__":
    model_responses = []  # store results for later evaluation

    for i, prompt in enumerate(test_prompts, 1):
        #print(f"\nPrompt {i}: {prompt}")
        try:
            result = fetch_category_and_keywords(prompt)
            model_responses.append(result)  # Save to list
            #print(json.dumps(result, indent=2))
        except Exception as e:
            print(f"Error processing prompt {i}: {e}")
            model_responses.append({"Categories": [], "Keywords": []})  # append fallback in case of error

def compute_category_jaccard(manual_responses, model_responses):
    # extract categories
    manual_categories = [entry["Categories"] for entry in manual_responses]
    model_categories = [entry["Categories"] for entry in model_responses]

    # binarize the label sets for Jaccard computation
    mlb = MultiLabelBinarizer()
    binary = mlb.fit_transform(manual_categories + model_categories)
    manual_bin = binary[:len(manual_categories)]
    model_bin = binary[len(manual_categories):]

    # compute Jaccard score for each pair
    jaccard_scores = [
        jaccard_score(manual, model) if (manual + model).any() else 1.0
        for manual, model in zip(manual_bin, model_bin)
    ]

    return jaccard_scores

jaccard_scores = compute_category_jaccard(manual_responses, model_responses)
print(f"Average Category Jaccard: {sum(jaccard_scores)/len(jaccard_scores):.2f}")

for i, (human, model) in enumerate(zip(manual_responses, model_responses), 1):
    human_set = set(human["Categories"])
    model_set = set(model["Categories"])
    jaccard = len(human_set & model_set) / len(human_set | model_set) if human_set | model_set else 1.0
    print(f"Prompt {i}: Jaccard = {jaccard:.2f}")
    if jaccard < 1.0:
        print(f"  Human: {human_set}")
        print(f"  Model: {model_set}")

###### KEYWORDS EVALUATION ######

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# load sentence transformer model
model = SentenceTransformer('all-MiniLM-L6-v2')

def compute_keyword_similarity(manual_responses, model_responses):
    similarities = []

    for i, (manual, model_) in enumerate(zip(manual_responses, model_responses)):
        manual_keywords = manual["Keywords"]
        model_keywords = model_["Keywords"]

        if not manual_keywords or not model_keywords:
            similarities.append(1.0 if manual_keywords == model_keywords else 0.0)
            continue

        # encode both sets
        manual_embeds = model.encode(manual_keywords)
        model_embeds = model.encode(model_keywords)

        # compute pairwise cosine similarity
        sim_matrix = cosine_similarity(manual_embeds, model_embeds)

        # for each manual keyword, find the best matching model keyword
        best_similarities = sim_matrix.max(axis=1)

        # avg best matches as the score for this prompt
        avg_similarity = np.mean(best_similarities)
        similarities.append(avg_similarity)

    return similarities

keyword_scores = compute_keyword_similarity(manual_responses, model_responses)
print(f"Average Keyword Semantic Similarity: {np.mean(keyword_scores):.2f}")

for i, (manual, model_, score) in enumerate(zip(manual_responses, model_responses, keyword_scores), 1):
    print(f"\nPrompt {i}:")
    print(f"Manual Keywords: {manual['Keywords']}")
    print(f"Model  Keywords: {model_['Keywords']}")
    print(f"Semantic Similarity: {score:.2f}")