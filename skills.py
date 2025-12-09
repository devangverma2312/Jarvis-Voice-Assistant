import webbrowser
import wikipedia
import datetime
import requests
import os
import subprocess
import operator

from .config import WEATHER_API_KEY, MUSIC_LIBRARY, WEBSITES, DEFAULT_CITY


class SkillHandler:
    def __init__(self, core):
        """
        core: JarvisCore instance (for speak(), etc.)
        """
        self.core = core

    # ----- Basic skills -----

    def handle_time(self):
        """Speak current time."""
        now = datetime.datetime.now()
        time_str = now.strftime("The time is %I:%M %p")
        self.core.speak(time_str)

    def handle_weather(self, city=None):
        """Get and speak weather information for a city."""
        if not city:
            city = DEFAULT_CITY

        if not WEATHER_API_KEY:
            self.core.speak("Weather API key is not configured.")
            return

        try:
            url = (
                f"http://api.openweathermap.org/data/2.5/weather"
                f"?q={city}&appid={WEATHER_API_KEY}&units=metric"
            )
            response = requests.get(url, timeout=5).json()
            if response.get("cod") != 200:
                self.core.speak(f"Weather data not available for {city}.")
                return

            temp = response["main"]["temp"]
            desc = response["weather"][0]["description"]
            weather_str = f"In {city}, it is {temp} degrees Celsius with {desc}."
            self.core.speak(weather_str)
        except Exception as e:
            print(f"Weather error: {e}")
            self.core.speak("Sorry, the weather service is currently unavailable.")

    def handle_wikipedia(self, topic):
        """Speak a short Wikipedia summary of a topic."""
        if not topic:
            self.core.speak("Please tell me what topic you want from Wikipedia.")
            return

        try:
            summary = wikipedia.summary(topic, sentences=2)
            self.core.speak(f"Wikipedia says: {summary}")
        except wikipedia.exceptions.PageError:
            self.core.speak(f"No Wikipedia page found for {topic}.")
        except wikipedia.exceptions.DisambiguationError as e:
            # Suggest the first option if ambiguous
            self.core.speak(f"Multiple results found. For example, {e.options[0]}.")

    def handle_music(self, song):
        """Play music from the library or via YouTube search."""
        if not song:
            self.core.speak("Please tell me which song to play.")
            return

        song_key = song.lower().strip()
        url = MUSIC_LIBRARY.get(
            song_key,
            f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"
        )
        webbrowser.open(url)
        self.core.speak(f"Playing {song}")

    def handle_website(self, site):
        """Open a website from the pre-defined list."""
        if not site:
            self.core.speak("Please tell me which website to open.")
            return

        url = WEBSITES.get(site.lower())
        if url:
            webbrowser.open(url)
            self.core.speak(f"Opening {site}")
        else:
            self.core.speak(f"I don't know the website {site}.")

    def handle_system(self, command):
        """Simple system commands like calculator, notepad, volume."""
        cl = command.lower()
        if "notepad" in cl:
            subprocess.Popen(["notepad.exe"])
            self.core.speak("Opening Notepad.")
        elif "calculator" in cl:
            subprocess.Popen(["calc.exe"])
            self.core.speak("Opening Calculator.")
        else:
            self.core.speak("I don't recognize that system command yet.")

    def handle_help(self):
        """Explain what Jarvis can do."""
        self.core.speak(
            "You can ask for time, weather, Wikipedia, to play music, "
            "open websites like YouTube or Google, open calculator or notepad, "
            "do basic calculations like two plus three, and ask general questions."
        )

    # ----- Calculator helpers -----

    def _parse_math(self, command: str):
        """
        Parse very simple math expressions from speech.
        Supports phrases like:
          '2 plus 3'
          'ten minus four'
          '6 multiplied by 7'
          '8 divided by 2'
        Returns: (a: float, operator_symbol: str, b: float) or (None, None, None)
        """
        text = command.lower().replace("by", " ")
        words = text.split()

        # Mapping words to operator symbols
        op_words = {
            "plus": "+",
            "add": "+",
            "added": "+",
            "minus": "-",
            "subtract": "-",
            "subtracted": "-",
            "times": "*",
            "multiplied": "*",
            "multiply": "*",
            "into": "*",
            "x": "*",
            "divide": "/",
            "divided": "/",
            "over": "/",
            "upon": "/",
        }

        numbers = []
        op_symbol = None

        for w in words:
            if w in op_words and op_symbol is None:
                op_symbol = op_words[w]
            else:
                # Try converting word to number
                try:
                    numbers.append(float(w))
                except ValueError:
                    # Ignore non-numeric words
                    continue

        if len(numbers) == 2 and op_symbol:
            return numbers[0], op_symbol, numbers[1]
        return None, None, None

    def handle_calculation(self, command: str):
        """Do a basic arithmetic calculation from voice command."""
        a, op, b = self._parse_math(command)

        if op is None:
            self.core.speak("Sorry, I could not understand the calculation.")
            return

        ops_func = {
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "/": operator.truediv,
        }

        try:
            result = ops_func[op](a, b)
            # Remove .0 for integers
            if result == int(result):
                result = int(result)
            self.core.speak(f"The result is {result}.")
        except ZeroDivisionError:
            self.core.speak("Division by zero is not allowed.")
        except Exception:
            self.core.speak("Something went wrong with the calculation.")

    # ----- Command router -----

    def process(self, command: str) -> bool:
        """
        Decide which skill to run.
        Returns True if a skill handled the command,
        False if it should fall back to AI.
        """
        if not command:
            return True  # already handled with "didn't catch that"

        cl = command.lower()

        if "time" in cl:
            self.handle_time()
        elif "weather" in cl:
            city = cl.split("in")[-1].strip() if "in" in cl else None
            self.handle_weather(city)
        elif "wikipedia" in cl or "wiki" in cl:
            topic = cl.replace("wikipedia", "").replace("wiki", "").strip()
            self.handle_wikipedia(topic)
        elif "play" in cl:
            song = cl.replace("play", "").strip()
            self.handle_music(song)
        elif "open" in cl:
            site = cl.replace("open", "").strip()
            self.handle_website(site)
        elif any(word in cl for word in ["calculator", "notepad"]):
            self.handle_system(cl)
        elif "help" in cl:
            self.handle_help()
        elif any(
            word in cl
            for word in [
                "plus",
                "minus",
                "multiplied",
                "multiply",
                "times",
                "divided",
                "divide",
                "add",
                "subtract",
            ]
        ):
            self.handle_calculation(cl)
        elif any(word in cl for word in ["exit", "quit", "bye", "goodbye"]):
            self.core.speak("Goodbye! Have a great day!")
            os._exit(0)
        else:
            # Not handled here → let AI answer
            return False

        return True

