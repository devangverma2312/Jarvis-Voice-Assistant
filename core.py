import speech_recognition as sr
import pyttsx3
import logging
from .config import TTS_RATE

# Configure logging from file
import logging.config
logging.config.fileConfig('logging.conf', disable_existing_loggers=False)
logger = logging.getLogger(__name__)

class JarvisCore:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', TTS_RATE)
        self._calibrate_microphone()
        logger.info("JarvisCore initialized successfully")

    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        logger.info("Calibrating microphone...")
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        logger.info("Microphone calibration complete")

    def speak(self, text):
        """Convert text to speech"""
        logger.info(f"Speaking: {text[:50]}...")
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()

    def listen_wake_word(self, timeout=10):
        """Listen for wake word continuously"""
        try:
            with self.mic as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=3)
            text = self.recognizer.recognize_google(audio).lower()
            logger.info(f"Wake word detected: '{text}'")
            return "jarvis" in text.lower()
        except sr.UnknownValueError:
            return False
        except sr.RequestError as e:
            logger.error(f"Wake word recognition error: {e}")
            return False

    def listen_command(self):
        """Listen for user command after wake word"""
        try:
            self.speak("Yes, how can I help?")
            with self.mic as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
            command = self.recognizer.recognize_google(audio).lower()
            logger.info(f"Command received: '{command}'")
            return command
        except sr.UnknownValueError:
            self.speak("Sorry, I didn't understand that.")
            return ""
        except sr.RequestError as e:
            self.speak("Speech service unavailable.")
            logger.error(f"Command recognition error: {e}")
            return ""
