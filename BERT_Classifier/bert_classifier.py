import torch
from torch import nn
from transformers import DistilBertTokenizer
from transformers import DistilBertModel
import torch.nn.functional as F


# Create the BERT-based model class
class Classifier(nn.Module):
    """
    Our classifier model.
    It uses BERT as the base model and adds a classification head on top.
    """
    def __init__(self, n_classes=2):
        super(Classifier, self).__init__()
        # Load the pre-trained BERT model
        self.bert = DistilBertModel.from_pretrained('distilbert-base-uncased')

        self.pre_classifier = torch.nn.Linear(768, 768)

        # Add a dropout layer for regularization
        self.dropout = nn.Dropout(p=0.3) 
        # Add a linear layer for classification
        # BERT base output dimension is 768
        self.classifier = nn.Linear(self.bert.config.hidden_size, n_classes)

    def forward(self, input_ids, attention_mask):
        # Get BERT outputs
        # We only need the [CLS] token output for classification
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask
        )
        
        hidden_state = outputs[0]
        pooler = hidden_state[:, 0]
        pooler = self.pre_classifier(pooler)
        pooler = torch.nn.Tanh()(pooler)

        # Apply dropout
        output = self.dropout(pooler)

        # Get logits through the classifier
        return self.classifier(output)
    

def predict_sentiment(query, model, tokenizer, device, max_length=64):
    # Set the model to evaluation mode
    model.eval()

    # Tokenize the input text
    encoding = tokenizer.encode_plus(
        query,
        add_special_tokens=True,      # Adds [CLS] and [SEP]
        max_length=max_length,
        return_token_type_ids=False,
        padding='max_length',         # Pads to max_length
        truncation=True,              # Truncates if too long
        return_attention_mask=True,
        return_tensors='pt'
    )

    # Move inputs to the device (CPU or GPU)
    input_ids = encoding['input_ids'].to(device)
    attention_mask = encoding['attention_mask'].to(device)

    # Forward pass without calculating gradients
    with torch.no_grad():
        outputs = model(input_ids=input_ids, attention_mask=attention_mask)

    # Apply softmax to get probabilities
    probabilities = F.softmax(outputs, dim=1)

    # Check if probability for relevant is greater than the threshold, 0.3
    if probabilities[0][1].item() > 0.3:
        pred_class = "relevant"
    else:
        pred_class = "irrelevant"

    return pred_class



