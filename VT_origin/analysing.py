import spacy

# Load the spaCy model for entity recognition
nlp = spacy.load('en_core_web_sm')

# Function to extract entities from text using spaCy
def extract_entities(text):
    doc = nlp(text)
    entities = set((ent.text,ent.label_) for ent in doc.ents)
    return entities

def extract_sentences(text):
    # Processing the article with spaCy
    doc = nlp(text)
    # Optional: Remove unwanted elements (e.g., extra spaces, special characters)
    cleaned_text = ' '.join([sent.text for sent in doc.sents])  # Keep only the sentences
    return cleaned_text