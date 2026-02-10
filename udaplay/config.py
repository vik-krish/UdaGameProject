from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# The project spec loads from config.env
load_dotenv('config.env')

@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv('OPENAI_API_KEY', '')
    tavily_api_key: str = os.getenv('TAVILY_API_KEY', '')

    chroma_path: str = os.getenv('CHROMA_PATH', './chroma_db')
    chroma_collection: str = os.getenv('CHROMA_COLLECTION', 'games')
    memory_path: str = os.getenv('MEMORY_PATH', './memory.json')

    top_k: int = int(os.getenv('TOP_K', '5'))
    retrieval_threshold: float = float(os.getenv('RETRIEVAL_THRESHOLD', '0.60'))
    final_threshold: float = float(os.getenv('FINAL_THRESHOLD', '0.65'))

settings = Settings()

# Spec-required asserts
assert settings.openai_api_key, 'OPENAI_API_KEY is not set in config.env'
assert settings.tavily_api_key, 'TAVILY_API_KEY is not set in config.env'
