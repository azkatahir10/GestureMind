import os
import random
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
client = None

if API_KEY:
    client = Groq(api_key=API_KEY)

# Contextual local fallback lines aligned with your specific tone selections
LOCAL_QUOTES = {
    "Comfort": "Take a deep breath. Everything is going to be alright, trust the process.",
    "Unconditional Worth": "The world is full of love. Your human worth is never tied to a single achievement.",
    "Stoic Acceptance": "Let go of what your hands can't handle. Life goes on beautifully.",
    "Sarcasm": "Wisdom has been chasing them for miles, but wow, they are always faster.",
    "Faith": "Put your trust in Allah. When He closes one door, He opens an entire horizon.",
    "Happiness": "Smiling is contagious, keep radiating that pure joy!",
    "Support": "You are never alone on this journey. Lean on the network around you.",
    "Focus": "Filter out the background noise. Your vision requires complete alignment.",
    "Reflection": "Quiet parameters reveal profound maps. Look inward to clear the path forward."
}

def get_local_quote(category):
    return LOCAL_QUOTES.get(category, "Keep moving forward with your head held high.")

def get_groq_quote(category):
    if client is None:
        return get_local_quote(category)

    # Context mapping to build accurate system guidelines
    tone_instructions = ""
    if category == "Comfort":
        tone_instructions = "Provide deep reassurance and comforting energy. Reassure them that everything is going to be perfectly alright."
    elif category == "Unconditional Worth":
        tone_instructions = "Focus on warmth and unconditional self-worth. Emphasize that their value is inherent and never tied to a single success or achievement."
    elif category == "Stoic Acceptance":
        tone_instructions = "Focus on letting go of unchangeable external events, finding inner calm, and moving along because life goes on."
    elif category == "Sarcasm":
        tone_instructions = "Write a sharp, funny, existential, sarcastic joke or observation about how silly or clueless people can be (e.g., wisdom chasing people, but they run faster)."
    elif category == "Faith":
        tone_instructions = "Write a deeply beautiful, inspiring, and comforting quote referencing trust in Allah, prayers being answered, or divine timing."
    else:
        tone_instructions = f"Provide an inspiring, creative motivational quote matching the vibe of {category}."

    prompt = f"""
You are a witty, deeply insightful personal philosopher. 
Generate ONE single line matching these conditions:
- Topic/Vibe: {category}
- Tone Guide: {tone_instructions}
- Length Constraint: Maximum 15 words.
- Formatting: Absolutely NO quotation marks. Return ONLY the raw textual sentence itself.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.85,
            max_completion_tokens=50
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"\n====== GROQ ERROR: {e} ======\n")
        return get_local_quote(category)