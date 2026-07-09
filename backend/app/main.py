"""
Aegis AI FastAPI Backend Application Main Entrypoint.
Initializes database engines, logs, dependency registration, and dynamic modules scan routines.
"""

import contextlib
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.database import engine, Base
from app.core.di import register_dependency
from app.api.router import root_router

# Services Imports
from app.services.ai.openai_service import OpenAIService
from app.services.ai.ollama_service import OllamaService
from app.services.ai.planner_service import PlannerService
from app.services.automation.pyautogui_service import PyAutoGUIService
from app.services.automation.process_service import ProcessService
from app.services.automation.win32_service import Win32Service
from app.services.automation.ui_automation_service import UIAutomationService
from app.services.speech.whisper_service import WhisperService
from app.services.speech.tts_service import TTSService
from app.services.vision.opencv_service import OpenCVService
from app.services.vision.easyocr_service import EasyOCRService
from app.services.memory.faiss_service import FAISSService
from app.services.memory.vector_store import VectorStoreManager

# Modules Scan Imports
from app.modules.loader import ModuleLoader
from app.modules.registry import ModuleRegistry
from app.core.database import SessionLocal


def init_dependency_injection() -> None:
    """Registers singleton service configurations in the DI container."""
    # AI Providers setup
    openai_srv = OpenAIService()
    ollama_srv = OllamaService()
    active_ai = openai_srv if settings.ai.default_provider == "openai" else ollama_srv

    planner_srv = PlannerService(ai_service=active_ai)
    pyautogui_srv = PyAutoGUIService()
    process_srv = ProcessService()
    win32_srv = Win32Service()
    ui_automation_srv = UIAutomationService()
    whisper_srv = WhisperService()
    tts_srv = TTSService()
    opencv_srv = OpenCVService()
    easyocr_srv = EasyOCRService()
    faiss_srv = FAISSService()
    vector_store_srv = VectorStoreManager(faiss_srv)

    # Register in container
    register_dependency(OpenAIService, openai_srv)
    register_dependency(OllamaService, ollama_srv)
    register_dependency(PlannerService, planner_srv)
    register_dependency(PyAutoGUIService, pyautogui_srv)
    register_dependency(ProcessService, process_srv)
    register_dependency(Win32Service, win32_srv)
    register_dependency(UIAutomationService, ui_automation_srv)
    register_dependency(WhisperService, whisper_srv)
    register_dependency(TTSService, tts_srv)
    register_dependency(OpenCVService, opencv_srv)
    register_dependency(EasyOCRService, easyocr_srv)
    register_dependency(FAISSService, faiss_srv)
    register_dependency(VectorStoreManager, vector_store_srv)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages FastAPI application startup and shutdown lifecycles.
    """
    # 1. Setup global logger
    setup_logging()
    logging.info("Starting Aegis AI Application Core...")

    # 2. Setup SQLite tables (or run migrations)
    Base.metadata.create_all(bind=engine)

    # 3. Register service implementations in Dependency Container
    init_dependency_injection()

    # 4. Scan and mount dynamic modules (supporting 100+ modules)
    db = SessionLocal()
    try:
        registry = ModuleRegistry(db)
        loader = ModuleLoader()
        active_configs = registry.get_active_configs()
        loaded_modules = loader.scan_and_load(active_configs)

        # Initialize loaded modules
        for mod in loaded_modules.values():
            await mod.initialize()
            custom_router = mod.get_router()
            if custom_router:
                app.include_router(custom_router, prefix=settings.app.api_prefix)
    finally:
        db.close()

    yield

    # Teardown logic
    logging.info("Shutting down Aegis AI Application Core...")


# Instantiate application
app = FastAPI(
    title=settings.app.name,
    version=settings.app.version,
    lifespan=lifespan
)

# Cors settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(root_router)
