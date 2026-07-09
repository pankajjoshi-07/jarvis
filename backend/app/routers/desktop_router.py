"""
Aegis Desktop Router.
Routes text commands to WindowController methods.
"""

import re
import logging
from app.automation import application_controller

logger = logging.getLogger("AegisVoice")

# Pre-compiled regular expressions for desktop application controls
MINIMIZE_RE = re.compile(r'\bminimize\s+(.+)$', re.IGNORECASE)
MAXIMIZE_RE = re.compile(r'\bmaximize\s+(.+)$', re.IGNORECASE)
RESTORE_RE = re.compile(r'\brestore\s+(.+)$', re.IGNORECASE)
FOCUS_RE = re.compile(r'\bfocus\s+(.+)$', re.IGNORECASE)
SWITCH_TO_RE = re.compile(r'\bswitch\s+to\s+(.+)$', re.IGNORECASE)
BRING_TO_FRONT_RE = re.compile(r'\bbring\s+(.+)\s+to\s+front\b', re.IGNORECASE)
SHOW_RE = re.compile(r'\bshow\s+(.+)$', re.IGNORECASE)
ACTIVATE_RE = re.compile(r'\bactivate\s+(.+)$', re.IGNORECASE)

def clean_app_name(name: str) -> str:
    """
    Cleans up the captured application name by stripping leading/trailing punctuation or filler keywords.
    """
    cleaned = name.strip()
    # Strip punctuation first
    cleaned = re.sub(r'[.,!?]', '', cleaned)
    
    fillers_start = [
        "can you", "could you", "please", "bring", "show", "activate", 
        "focus", "switch to", "open", "launch", "start", "run", "close", 
        "exit", "terminate", "kill"
    ]
    fillers_end = [
        "right now", "thank you", "for me", "please", "now", "thanks", 
        "quickly", "for", "me"
    ]
    
    changed = True
    while changed:
        changed = False
        lower_cleaned = cleaned.lower()
        
        # Strip leading filler words/phrases
        for f in fillers_start:
            if lower_cleaned.startswith(f + " ") or lower_cleaned == f:
                cleaned = cleaned[len(f):].strip()
                lower_cleaned = cleaned.lower()
                changed = True
                break
                
        # Strip trailing filler words/phrases
        for f in fillers_end:
            if lower_cleaned.endswith(" " + f) or lower_cleaned == f:
                cleaned = cleaned[:-len(f)].strip()
                lower_cleaned = cleaned.lower()
                changed = True
                break
                
    return cleaned

def route_desktop_command(text: str) -> bool:
    """
    Parses desktop window management commands using compiled regexes and executes actions.
    Supports:
    - Minimize <app>
    - Maximize <app>
    - Restore <app>
    - Focus <app> / Switch to <app> / Bring <app> to front / Show <app> / Activate <app>
    """
    logger.info(f"Desktop Router: evaluating command '{text}'")
    if not text:
        return False

    text_clean = text.strip()

    # 1. Minimize: "minimize <app>"
    m = MINIMIZE_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.minimize_application(app_name)

    # 2. Maximize: "maximize <app>"
    m = MAXIMIZE_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.maximize_application(app_name)

    # 3. Restore: "restore <app>"
    m = RESTORE_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.restore_application(app_name)

    # 4. Focus: "focus <app>"
    m = FOCUS_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.focus_application(app_name)

    # 5. Switch to: "switch to <app>"
    m = SWITCH_TO_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.focus_application(app_name)

    # 6. Bring to front: "bring <app> to front"
    m = BRING_TO_FRONT_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.focus_application(app_name)

    # 7. Show: "show <app>"
    m = SHOW_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.focus_application(app_name)

    # 8. Activate: "activate <app>"
    m = ACTIVATE_RE.search(text_clean)
    if m:
        app_name = clean_app_name(m.group(1))
        return application_controller.focus_application(app_name)

    logger.warning(f"Desktop Router: command '{text}' did not match any routing rules.")
    return False
