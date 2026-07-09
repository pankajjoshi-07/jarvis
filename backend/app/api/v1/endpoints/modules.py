"""
Aegis AI Modules and Extensions configuration manager.
Supports runtime activation, scanning, and loading of custom modules (supporting 100+).
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.module import ModuleModel
from app.schemas.module import ModuleCreate, ModuleUpdate, ModuleResponse
from app.modules.registry import ModuleRegistry

router = APIRouter()


@router.get("/", response_model=List[ModuleResponse])
async def list_modules(db: Session = Depends(get_db)):
    """
    Lists all modules registered in the SQLite modules database.
    """
    return db.query(ModuleModel).all()


@router.post("/register", response_model=ModuleResponse)
async def register_module(
    payload: ModuleCreate,
    db: Session = Depends(get_db)
):
    """
    Registers a new plugin module properties in the registry database.
    """
    registry = ModuleRegistry(db)
    module = registry.register_new_module(
        module_id=payload.id,
        name=payload.name,
        version=payload.version,
        entry_point=payload.entry_point,
        description=payload.description
    )
    return module


@router.put("/{module_id}", response_model=ModuleResponse)
async def update_module_config(
    module_id: str,
    payload: ModuleUpdate,
    db: Session = Depends(get_db)
):
    """
    Toggles dynamic state or updates configuration parameters for a module.
    """
    module = db.query(ModuleModel).filter(ModuleModel.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Module not found.")
    if payload.enabled is not None:
        module.enabled = payload.enabled
    if payload.config is not None:
        module.config = payload.config
    db.commit()
    db.refresh(module)
    return module
