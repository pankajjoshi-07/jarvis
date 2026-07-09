"""
Aegis Application Registry.
Centralizes all application aliases, process executables, and resolution mappings.
"""

from typing import Optional, List, Dict

APP_ALIASES: Dict[str, List[str]] = {
    "chrome": ["chrome", "google chrome", "chrome.exe", "google chrome browser"],
    "edge": ["edge", "microsoft edge", "msedge.exe", "edge.exe", "ms edge"],
    "vscode": ["vscode", "vs code", "visual studio code", "code.exe", "code"],
    "notepad": ["notepad", "note pad", "notepad.exe", "note book", "notebook"],
    "calculator": ["calculator", "calc", "calc.exe", "calculatorapp.exe"],
    "explorer": ["explorer", "file explorer", "explorer.exe", "file manager", "files", "documents folder", "my computer", "this pc", "open directory"],
    "firefox": ["firefox", "firefox.exe"],
    "brave": ["brave", "brave.exe"],
    "opera": ["opera", "opera.exe"],
    "settings": ["settings", "setting", "ms-settings:", "window settings", "windows settings", "system settings"],
}

APP_EXECUTABLES: Dict[str, str] = {
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "vscode": "Code.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "firefox": "firefox.exe",
    "brave": "brave.exe",
    "opera": "opera.exe",
    "settings": "ms-settings:",
}

import re

def resolve_to_canonical_app(name: str) -> Optional[str]:
    """
    Resolves any friendly name variation or executable name into the canonical app key (e.g. 'chrome').
    """
    if not name:
        return None
        
    name_clean = name.lower().strip()
    # 1. First-pass: Check direct matching in aliases
    for app_key, aliases in APP_ALIASES.items():
        if name_clean in aliases:
            return app_key
            
    # 2. Second-pass: Check word-boundary matching to prevent false positives (e.g. 'chromedriver')
    for app_key, aliases in APP_ALIASES.items():
        for alias in aliases:
            pattern = re.compile(rf'\b{re.escape(alias)}\b', re.IGNORECASE)
            if pattern.search(name_clean):
                return app_key
                
    return None

def get_process_name(app_key: str) -> str:
    """
    Returns the process executable name (e.g. 'chrome.exe') for a canonical app key.
    """
    return APP_EXECUTABLES.get(app_key, app_key + ".exe")
