import requests
import logging
from .config import PERPLEXITY_API_KEY, PERPLEXITY_MODEL, MAX_TOKENS

logger = logging.getLogger(__name__)

class PerplexityClient:
    def __init__(self):
        self.api_key = PERPLEXITY_API_KEY
        self.base_url = "https://api.perplexity.ai/chat/completions"

    def ask(self, question):
        """Query Perplexity AI"""
        if not self.api_key:
            return "Perplexity API key not configured. Check your .env file."
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": PERPLEXITY_MODEL,
                "messages": [{"role": "user", "content": question}],
                "max_tokens": MAX_TOKENS,
                "temperature": 0.7
            }
            response = requests.post(self.base_url, headers=headers, json=data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                answer = result["choices"][0]["message"]["content"].strip()
                logger.info("Perplexity query successful")
                return answer
            else:
                logger.error(f"Perplexity API error: {response.text}")
                return "Perplexity service temporarily unavailable."
        except Exception as e:
            logger.error(f"Perplexity request failed: {e}")
            return "Network error connecting to AI service."
