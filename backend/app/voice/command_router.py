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
}

def find_executable(name: str) -> Optional[str]:
    """
    Locates an executable on Windows by checking PATH, Registry App Paths, 
    and common application installation folders. Returns absolute path or None.
    Caches resolved paths to avoid repeated disk/registry lookups.
    """
    if name in _EXE_CACHE:
        logger.info(f"find_executable: Found '{name}' in cache -> '{_EXE_CACHE[name]}'")
        return _EXE_CACHE[name]

    logger.info(f"find_executable: Resolving path for executable '{name}'")

    # 1. Check system PATH
    path = shutil.which(name)
    logger.info(f"find_executable: PATH lookup result for '{name}' -> '{path}'")
    if path:
        _EXE_CACHE[name] = path
        logger.info(f"find_executable: Resolved final path for '{name}' -> '{path}'")
        return path

    # 2. Check Windows Registry App Paths (HKEY_CURRENT_USER and HKEY_LOCAL_MACHINE)
    # Query both 32-bit and 64-bit registry views to bypass WoW64 redirection
    for root_name, root in [("HKCU", winreg.HKEY_CURRENT_USER), ("HKLM", winreg.HKEY_LOCAL_MACHINE)]:
        for sam_name, sam in [("default", 0), ("64key", winreg.KEY_WOW64_64KEY), ("32key", winreg.KEY_WOW64_32KEY)]:
            try:
                key_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{name}"
                logger.info(f"find_executable: Testing Registry App Path key '{root_name}\\{key_path}' (view: {sam_name})")
                with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ | sam) as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    logger.info(f"find_executable: Registry query raw value -> '{val}'")
                    if val:
                        # Strip surrounding quotes if present in registry value
                        val_cleaned = val.strip('"').strip("'")
                        logger.info(f"find_executable: Registry query testing path -> '{val_cleaned}'")
                        if os.path.exists(val_cleaned):
                            _EXE_CACHE[name] = val_cleaned
                            logger.info(f"find_executable: Registry lookup result -> SUCCESS: '{val_cleaned}'")
                            logger.info(f"find_executable: Resolved final path for '{name}' -> '{val_cleaned}'")
                            return val_cleaned
                        else:
                            logger.warning(f"find_executable: Path in registry does not exist: '{val_cleaned}'")
            except Exception:
                # Silently skip missing registry keys
                pass

    logger.info(f"find_executable: Registry lookup result -> FAILED")

    # 3. Check common folder structures
    # Explicitly check C:\Program Files to bypass Wow64 redirection if running inside 32-bit Python on 64-bit Windows
    common_dirs = [
        "C:\\Program Files",
        "C:\\Program Files (x86)",
        os.environ.get("ProgramW6432", "C:\\Program Files"),
        os.environ.get("ProgramFiles", "C:\\Program Files"),
        os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
        os.environ.get("LocalAppData", ""),
    ]
    # Remove duplicate candidate directories and filter empty ones
    unique_dirs = []
    for cd in common_dirs:
        if cd and cd not in unique_dirs:
            unique_dirs.append(cd)

    logger.info(f"find_executable: Candidate directories to search: {unique_dirs}")
    
    sub_paths = []
    name_lower = name.lower()
    if "chrome" in name_lower:
        sub_paths = [r"Google\Chrome\Application\chrome.exe"]
    elif "msedge" in name_lower or "edge" in name_lower:
        sub_paths = [r"Microsoft\Edge\Application\msedge.exe"]
    elif "code" in name_lower:
        sub_paths = [
            r"Programs\Microsoft VS Code\Code.exe",
            r"Programs\Microsoft VS Code\bin\code.cmd"
        ]

    for d in unique_dirs:
        for sp in sub_paths:
            full_path = os.path.join(d, sp)
            logger.info(f"find_executable: Testing file path -> '{full_path}'")
            if os.path.exists(full_path):
                _EXE_CACHE[name] = full_path
                logger.info(f"find_executable: Resolved final path for '{name}' -> '{full_path}'")
                return full_path

    logger.info(f"find_executable: Resolved final path for '{name}' -> None")
    return None

def close_application(executable_name: str) -> bool:
    """
    Terminates all running processes whose name matches the target executable name or its common variations.
    Returns True if at least one process was terminated, False if the application was not running.
    """
    logger.info("Closing application...")
    target_lower = executable_name.lower().strip()
    
    # Map friendly/generic target names to all possible process names
    target_names = {target_lower}
    if target_lower == "calc.exe":
        target_names.update(["calculator.exe", "calculatorapp.exe"])
    elif target_lower == "code.exe":
        target_names.add("code.exe")
    elif target_lower == "msedge.exe":
        target_names.add("edge.exe")

    found = False
    for proc in psutil.process_iter(['name']):
        try:
            name = proc.info['name']
            if name and name.lower() in target_names:
                proc.terminate()
                found = True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    if found:
        logger.info("Application closed successfully.")
        return True
    else:
        logger.info("Application not running.")
        return False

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

            if ":" in exe_name:
                exe_path = exe_name
            else:
                exe_path = find_executable(exe_name)

            if not exe_path:
                logger.error(f"Execution failed: Executable '{exe_name}' not found for matched command '{matched_command}'.")
                return False

            try:
                if cmd_args is None:
                    # Application or URI: launch safely via Windows native os.startfile
                    logger.info(f"Executing: os.startfile('{exe_path}')")
                    os.startfile(exe_path)
                else:
                    # System command: run shell-less subprocess Popen list
                    logger.info(f"Executing: subprocess.Popen({cmd_args})")
                    subprocess.Popen(cmd_args)
                return True
            except Exception as e:
                logger.error(f"Failed to execute command for matched command '{matched_command}': {e}")
                return False

    # Low confidence fallback recommendations
    print("Did you mean:")
    print("- open notepad")
    print("- open chrome")
    print("- open calculator")
    return False
