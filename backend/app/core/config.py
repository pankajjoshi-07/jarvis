"""
Aegis AI System Configuration Module.
Responsible for reading environment variables and YAML settings file to compile application settings.
"""

from typing import List, Dict, Any
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml


class AppSettings(BaseModel):
    """General application settings."""
    name: str = "Aegis AI"
    version: str = "1.0.0"
    debug: bool = True
    host: str = "127.0.0.1"
    port: int = 8000
    api_prefix: str = "/api/v1"
    websocket_prefix: str = "/ws"


class DatabaseSettings(BaseModel):
    """Database configuration options."""
    url: str = "sqlite:///./aegis_ai.db"
    pool_size: int = 20
    max_overflow: int = 10


class OpenAISettings(BaseModel):
    """OpenAI API parameters."""
    api_key: str = "PLACEHOLDER"
    model: str = "gpt-4o"
    temperature: float = 0.2
    max_tokens: int = 2048


class OllamaSettings(BaseModel):
    """Local offline Ollama model settings."""
    base_url: str = "http://127.0.0.1:11434"
    model: str = "llama3"
    temperature: float = 0.2


class AISettings(BaseModel):
    """Combined AI Settings."""
    default_provider: str = "openai"
    openai: OpenAISettings = Field(default_factory=OpenAISettings)
    ollama: OllamaSettings = Field(default_factory=OllamaSettings)


class FAISSSettings(BaseModel):
    """Vector database details."""
    faiss_index_path: str = "./faiss_index"
    embedding_model: str = "all-MiniLM-L6-v2"
    dimension: int = 384
    similarity_threshold: float = 0.6


class WhisperSettings(BaseModel):
    """Speech transcription configurations."""
    model_size: str = "base"
    device: str = "cpu"
    compute_type: str = "float32"


class TTSSettings(BaseModel):
    """Speech generation voice configurations."""
    voice: str = "en-US-EmmaMultilingualNeural"
    rate: str = "+0%"
    volume: str = "+0%"


class SpeechSettings(BaseModel):
    """Speech services integration configurations."""
    whisper: WhisperSettings = Field(default_factory=WhisperSettings)
    tts: TTSSettings = Field(default_factory=TTSSettings)


class VisionSettings(BaseModel):
    """Vision and screen parsing models config."""
    ocr_languages: List[str] = ["en"]
    easyocr_gpu: bool = False
    screenshot_interval_sec: float = 2.0


class AutomationSettings(BaseModel):
    """Automation delay parameters."""
    enable_ui_automation: bool = True
    mouse_speed_sec: float = 0.5
    ui_cooldown_sec: float = 0.2


class Settings(BaseSettings):
    """Global system configuration model representing Aegis AI runtime variables."""
    model_config = SettingsConfigDict(
        env_prefix="AEGIS_",
        env_nested_delimiter="__",
        case_sensitive=False
    )

    app: AppSettings = Field(default_factory=AppSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    ai: AISettings = Field(default_factory=AISettings)
    memory: FAISSSettings = Field(default_factory=FAISSSettings)
    speech: SpeechSettings = Field(default_factory=SpeechSettings)
    vision: VisionSettings = Field(default_factory=VisionSettings)
    automation: AutomationSettings = Field(default_factory=AutomationSettings)

    @classmethod
    def load_from_yaml(cls, yaml_path: Path) -> "Settings":
        """Loads configuration overrides from YAML and returns settings instance."""
        if not yaml_path.exists():
            return cls()
        with open(yaml_path, "r", encoding="utf-8") as f:
            yaml_data = yaml.safe_load(f) or {}
        return cls.model_validate(yaml_data)


# Config singleton instance loaded using the default config file path
settings_path = Path(__file__).parents[3] / "config" / "settings.yaml"
settings = Settings.load_from_yaml(settings_path)
