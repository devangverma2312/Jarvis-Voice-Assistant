"""Jarvis Professional Voice Assistant"""
from .core import JarvisCore
from .skills import SkillHandler
from .ai_client import PerplexityClient

__version__ = "2.0.0"
__all__ = ["JarvisCore", "SkillHandler", "PerplexityClient"]
