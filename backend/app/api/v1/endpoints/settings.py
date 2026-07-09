"""
Aegis AI Config modification endpoint handlers.
Updates runtime properties in databases and config parameters.
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.setting import SettingModel
from app.schemas.setting import SettingUpdate, SettingResponse
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=Dict[str, Any])
async def list_configurations(db: Session = Depends(get_db)):
    """
    Returns active configs from both yaml memory settings and database overrides.
    """
    db_settings = db.query(SettingModel).all()
    overrides = {s.key: s.value for s in db_settings}
    return {
        "active_provider": settings.ai.default_provider,
        "openai_model": settings.ai.openai.model,
        "ollama_model": settings.ai.ollama.model,
        "db_overrides": overrides
    }


@router.put("/{key}", response_model=SettingResponse)
async def update_configuration_key(
    key: str,
    payload: SettingUpdate,
    db: Session = Depends(get_db)
):
    """
    Sets config parameters dynamically.
    """
    config_item = db.query(SettingModel).filter(SettingModel.key == key).first()
    if not config_item:
        config_item = SettingModel(key=key, value=payload.value)
        db.add(config_item)
    else:
        config_item.value = payload.value
    db.commit()
    db.refresh(config_item)
    return config_item
