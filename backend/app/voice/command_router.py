"""
Aegis AI Voice Command Router.
Parses transcription text using fuzzy string matching and executes system commands.
"""

import os
import shutil
import subprocess
import winreg
import psutil
from typing import Optional
from rapidfuzz import process, fuzz
from app.voice.logger import get_voice_logger
from app.automation import application_controller

logger = get_voice_logger()

# Global cache for resolved executable paths
_EXE_CACHE = {}

# Mapping of voice triggers to (target executable name, optional command argument list)
# If the command argument list is None, os.startfile is used directly.
COMMAND_MAP = {
    "open notepad": ("notepad.exe", None),
    "open chrome": ("chrome.exe", None),
    "open edge": ("msedge.exe", None),
    "open calculator": ("calc.exe", None),
    "open vscode": ("Code.exe", None),
    "open explorer": ("explorer.exe", None),
    "open settings": ("ms-settings:", None),
    "open control panel": ("control.exe", None),
    "shutdown": ("shutdown.exe", ["shutdown.exe", "/s", "/t", "10"]),
    "restart": ("shutdown.exe", ["shutdown.exe", "/r", "/t", "10"]),
    "sleep": ("rundll32.exe", ["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"]),
    "lock computer": ("rundll32.exe", ["rundll32.exe", "user32.dll,LockWorkStation"]),
    "close chrome": ("chrome.exe", "close"),
    "close edge": ("msedge.exe", "close"),
    "close firefox": ("firefox.exe", "close"),
    "close brave": ("brave.exe", "close"),
    "close opera": ("opera.exe", "close"),
    "close vscode": ("Code.exe", "close"),
    "close notepad": ("notepad.exe", "close"),
    "close calculator": ("calc.exe", "close"),
    "close explorer": ("explorer.exe", "close"),
    "close settings": ("ms-settings:", "close"),
}

# 50+ common speech variations mapped to standardized command keys
VARIATIONS = {
    # Notepad variations
    "note pad": "open notepad",
    "notepad": "open notepad",
    "note book": "open notepad",
    "notebook": "open notepad",
    "open note pad": "open notepad",
    "open notebook": "open notepad",
    "open notepad": "open notepad",
    "write notes": "open notepad",
    "start notepad": "open notepad",
    "launch notepad": "open notepad",
    "close notepad": "close notepad",
    "close note pad": "close notepad",
    "exit notepad": "close notepad",
    
    # Chrome variations
    "google chrome": "open chrome",
    "chrome browser": "open chrome",
    "launch chrome": "open chrome",
    "start chrome": "open chrome",
    "open chrome": "open chrome",
    "chrome": "open chrome",
    "web browser": "open chrome",
    "open browser": "open chrome",
    "google browser": "open chrome",
    "internet browser": "open chrome",

    # Edge variations
    "microsoft edge": "open edge",
    "edge browser": "open edge",
    "launch edge": "open edge",
    "start edge": "open edge",
    "open edge": "open edge",
    "edge": "open edge",
    "ms edge": "open edge",

    # Calculator variations
    "calculator": "open calculator",
    "calc": "open calculator",
    "open calculator": "open calculator",
    "open calc": "open calculator",
    "start calculator": "open calculator",
    "launch calculator": "open calculator",
    "math calculator": "open calculator",
    "run calculator": "open calculator",

    # VS Code variations
    "visual studio": "open vscode",
    "vs code": "open vscode",
    "code editor": "open vscode",
    "vscode": "open vscode",
    "open vscode": "open vscode",
    "open vs code": "open vscode",
    "launch vscode": "open vscode",
    "start vscode": "open vscode",
    "visual studio code": "open vscode",
    "code compiler": "open vscode",

    # File Explorer variations
    "open explorer": "open explorer",
    "file explorer": "open explorer",
    "explorer": "open explorer",
    "my computer": "open explorer",
    "this pc": "open explorer",
    "open file explorer": "open explorer",
    "files": "open explorer",
    "documents folder": "open explorer",
    "launch explorer": "open explorer",
    "open directory": "open explorer",

    # Settings variations
    "settings": "open settings",
    "open settings": "open settings",
    "system settings": "open settings",
    "windows settings": "open settings",
    "control settings": "open settings",
    "open window settings": "open settings",
    "configuration": "open settings",

    # Control Panel variations
    "control panel": "open control panel",
    "open control panel": "open control panel",
    "panel control": "open control panel",
    "system panel": "open control panel",
    "admin panel": "open control panel",

    # Shutdown variations
    "shutdown": "shutdown",
    "turn off": "shutdown",
    "power off": "shutdown",
    "shutdown computer": "shutdown",
    "turn off computer": "shutdown",
    "shutdown system": "shutdown",

    # Restart variations
    "restart": "restart",
    "reboot": "restart",
    "restart computer": "restart",
    "reboot computer": "restart",
    "restart system": "restart",

    # Sleep variations
    "sleep": "sleep",
    "suspend": "sleep",
    "standby": "sleep",
    "sleep mode": "sleep",
    "put to sleep": "sleep",
    "hibernate": "sleep",

    # Lock variations
    "lock computer": "lock computer",
    "lock pc": "lock computer",
    "lock screen": "lock computer",
    "lock system": "lock computer",
    "lock": "lock computer",

    # Close application variations
    "close chrome": "close chrome",
    "close google chrome": "close chrome",
    "exit chrome": "close chrome",
    "close edge": "close edge",
    "close microsoft edge": "close edge",
    "exit edge": "close edge",
    "close firefox": "close firefox",
    "exit firefox": "close firefox",
    "close brave": "close brave",
    "exit brave": "close brave",
    "close opera": "close opera",
    "exit opera": "close opera",
    "close vscode": "close vscode",
    "close vs code": "close vscode",
    "exit vscode": "close vscode",
    "close calculator": "close calculator",
    "close calc": "close calculator",
    "exit calculator": "close calculator",
    "close explorer": "close explorer",
    "close file explorer": "close explorer",
    "exit explorer": "close explorer",
    "close settings": "close settings",
    "close window settings": "close settings",
    "exit settings": "close settings",
    "close setting": "close settings",
    "exit setting": "close settings",
}

def find_executable(name: str) -> Optional[str]:
    """
    Locates an executable on Windows using the ApplicationController.
    """
    return application_controller.find_executable_path(name)

def close_application(executable_name: str) -> bool:
    """
    Closes running process instances of the target application using the ApplicationController.
    """
    return application_controller.close_application(executable_name)

def normalize_command(text: str) -> str:
    """Normalizes variation command phrases using a predefined map of 50+ speech variations."""
    t = text.strip().lower()
    
    # Direct mapping check
    if t in VARIATIONS:
        return VARIATIONS[t]
        
    # Substring / fuzzy keyword check fallback
    is_close = "close" in t or "exit" in t
    if is_close:
        if "notepad" in t or "note pad" in t:
            return "close notepad"
        if "chrome" in t:
            return "close chrome"
        if "edge" in t:
            return "close edge"
        if "calculator" in t or "calc" in t:
            return "close calculator"
        if "explorer" in t or "file manager" in t:
            return "close explorer"
        if "vscode" in t or "vs code" in t:
            return "close vscode"
        if "firefox" in t:
            return "close firefox"
        if "brave" in t:
            return "close brave"
        if "opera" in t:
            return "close opera"

    if "notepad" in t or "note pad" in t or "note-pad" in t:
        return "open notepad"
    if "chrome" in t:
        return "open chrome"
    if "calculator" in t or t == "calc" or "open calc" in t:
        return "open calculator"
    if "vs code" in t or "vscode" in t or "visual studio code" in t:
        return "open vscode"
    if "explorer" in t or "file manager" in t:
        return "open explorer"
    if "setting" in t:
        return "open settings"
    if "control panel" in t:
        return "open control panel"
    if "shutdown" in t or "turn off" in t:
        return "shutdown"
    if "restart" in t or "reboot" in t:
        return "restart"
    if "sleep" in t or "suspend" in t:
        return "sleep"
    if "lock" in t:
        return "lock computer"
        
    return t

def route_command(transcription: str) -> bool:
    """
    Fuzzy matches transcription text against supported commands.
    Spawns processes or closes applications on match, returning execution success status.
    """
    if not transcription:
        return False

    normalized_command = normalize_command(transcription)

    logger.info(f"Raw Whisper text: {transcription}")
    logger.info(f"Normalized text: {normalized_command}")

    choices = list(COMMAND_MAP.keys())
    result = process.extractOne(normalized_command, choices, scorer=fuzz.WRatio)

    if result:
        matched_command, score, _ = result
        logger.info(f"Matched command: {matched_command}")
        logger.info(f"Match confidence: {score:.2f}")

        if score >= 80.0:
            exe_name, cmd_args = COMMAND_MAP[matched_command]
            
            # Application closing handler
            if cmd_args == "close":
                return close_application(exe_name)

            return application_controller.open_application(exe_name, cmd_args)

    # Low confidence fallback recommendations
    print("Did you mean:")
    print("- open notepad")
    print("- open chrome")
    print("- open calculator")
    return False
