import re

def preprocess_text(text: str) -> str:
    """Basic text cleaning before embedding."""
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)  # Normalize whitespace
    text = re.sub(r"http\S+", "", text)  # Remove URLs
    text = text.strip()
    return text
