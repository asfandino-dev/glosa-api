from google import genai
from google.genai import types
from app.config import settings
from app.schemas import WordAnalysis

client = genai.Client(api_key=settings.gemini_api_key)

def analyze_word_with_gemini(word: str, book: str | None = None, context: str | None = None) -> WordAnalysis:
    prompt = f"Define en español de forma clara y concisa la palabra: '{word}'."
    if book:
        prompt += f" El lector la encontró leyendo el libro '{book}'."
    if context:
        prompt += f" Contexto donde aparece: '{context}'."
    prompt += " Devuelve una definición corta, máximo 3 sinónimos, máximo 2 antónimos y exactamente 2 ejemplos de uso."

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=WordAnalysis,
            temperature=0.2,
        ),
    )
    return WordAnalysis.model_validate_json(response.text)