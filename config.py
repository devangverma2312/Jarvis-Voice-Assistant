"""Jarvis configuration - all settings in one place"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Voice settings
WAKE_WORD = os.getenv("WAKE_WORD", "jarvis")
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Delhi")
TTS_RATE = 180

# Perplexity settings
PERPLEXITY_MODEL = "llama-3.1-sonar-small-128k-online"
MAX_TOKENS = 200

# Music library
MUSIC_LIBRARY = {
    "on the ground": "https://www.youtube.com/watch?v=CKZvWhCqx1s",
    "flower": "https://www.youtube.com/watch?v=YudHcBIxlYw",
    "solo": "https://www.youtube.com/watch?v=b73BI9eUkjM",
    "lalisa": "https://www.youtube.com/watch?v=awkkyBH2zEo"
}

# Websites
WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "whatsapp": "https://web.whatsapp.com",
    "gmail": "https://mail.google.com"
}
