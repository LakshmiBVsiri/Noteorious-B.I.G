import google.generativeai as genai
from .config import settings

genai.configure(api_key=settings.google_api_key)

def get_generation_model():
    return genai.GenerativeModel(settings.gemini_generation_model)

def embed_text(text: str) -> list[float]:
    # Uses the Embeddings API
    res = genai.embed_content(
        model=settings.gemini_embedding_model,
        content=text
    )
    return res['embedding']  # list[float]
