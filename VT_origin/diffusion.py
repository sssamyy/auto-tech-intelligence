from transformers import pipeline
import re
from transformers import BartTokenizer

# Load the DistilBART summarization pipeline
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
tokenizer = BartTokenizer.from_pretrained("facebook/bart-large-cnn")

def clean_text(text):
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Remove special characters and extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def generate_report(text):
    text = clean_text(text)
    finalsummary = summarizer(text, max_length=500, min_length=250, do_sample=False)
    
    return finalsummary[0]['summary_text']