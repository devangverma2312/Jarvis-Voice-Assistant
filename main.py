#!/usr/bin/env python3
"""Jarvis Professional Voice Assistant - Main Entry Point"""
import sys
import logging
from jarvis.core import JarvisCore
from jarvis.skills import SkillHandler
from jarvis.ai_client import PerplexityClient
from jarvis.config import WAKE_WORD

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Main application loop"""
    print("🚀 Jarvis Professional Assistant v2.0")
    print(f"👂 Listening for wake word: '{WAKE_WORD}'")
    
    # Initialize components
    core = JarvisCore()
    skills = SkillHandler(core)
    ai = PerplexityClient()
    
    core.speak("Jarvis Professional Edition initialized and ready!")
    
    while True:
        print("🔴 Listening for wake word...")
        if core.listen_wake_word():
            command = core.listen_command()
            if command:
                # Try skills first
                if not skills.process(command):
                    # Fallback to AI
                    print("🤖 Asking AI...")
                    response = ai.ask(command)
                    core.speak(response)
        else:
            print("😴 No wake word detected")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Jarvis shutting down gracefully...")
        sys.exit(0)
