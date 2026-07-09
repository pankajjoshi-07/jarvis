import os
import shutil
import subprocess
import winreg
import psutil
import logging
import pygetwindow as gw
import win32gui
import win32con
import win32process
from pywinauto import Application
from typing import Optional, List, Tuple

logger = logging.getLogger("AegisVoice")

from app.automation.application_registry import resolve_to_canonical_app, get_process_name

# Cache for resolved paths
_EXE_CACHE = {}

def resolve_process_name(name: str) -> str:
    """
    Normalizes generic application names into canonical process executable names using Application Registry.
    """
    app_key = resolve_to_canonical_app(name)
    if app_key:
        return get_process_name(app_key)
        
    # Default fallback
    name_clean = name.lower().strip()
    if not name_clean.endswith(".exe") and ":" not in name_clean:
        return name_clean + ".exe"
    return name_clean

def find_executable_path(name: str) -> Optional[str]:
    """
    Locates an executable on Windows by checking PATH, Registry App Paths, 
    and common application installation folders. Returns absolute path or None.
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
        return path

    # 2. Check Windows Registry App Paths (HKEY_CURRENT_USER and HKEY_LOCAL_MACHINE)
    for root_name, root in [("HKCU", winreg.HKEY_CURRENT_USER), ("HKLM", winreg.HKEY_LOCAL_MACHINE)]:
        for sam_name, sam in [("default", 0), ("64key", winreg.KEY_WOW64_64KEY), ("32key", winreg.KEY_WOW64_32KEY)]:
            try:
                key_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{name}"
                logger.info(f"find_executable: Testing Registry App Path key '{root_name}\\{key_path}' (view: {sam_name})")
                with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ | sam) as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    logger.info(f"find_executable: Registry query raw value -> '{val}'")
                    if val:
                        val_cleaned = val.strip('"').strip("'")
                        logger.info(f"find_executable: Registry query testing path -> '{val_cleaned}'")
                        if os.path.exists(val_cleaned):
                            _EXE_CACHE[name] = val_cleaned
                            logger.info(f"find_executable: Registry lookup result -> SUCCESS: '{val_cleaned}'")
                            return val_cleaned
                        else:
                            logger.warning(f"find_executable: Path in registry does not exist: '{val_cleaned}'")
            except Exception:
                pass

    logger.info(f"find_executable: Registry lookup result -> FAILED")

    # 3. Check common folder structures
    common_dirs = [
        "C:\\Program Files",
        "C:\\Program Files (x86)",
        os.environ.get("ProgramW6432", "C:\\Program Files"),
        os.environ.get("ProgramFiles", "C:\\Program Files"),
        os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
        os.environ.get("LocalAppData", ""),
    ]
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
                return full_path

    return None

def get_hwnd_by_app_name(app_name: str) -> Optional[int]:
    """
    Locates the window handle (HWND) for the first window matching the target app name partially or via process ID.
    """
    if not app_name:
        return None
        
    process_name = resolve_process_name(app_name).lower()
    app_lower = app_name.lower().strip()
    hwnds = []
    
    def enum_window_callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:
                # Match by title substring or process stem name in title
                if app_lower in title.lower() or (process_name.replace(".exe", "") in title.lower()):
                    hwnds.append(hwnd)
                    return True
                # Match by Process name mapping from Window PID
                try:
                    _, pid = win32process.GetWindowThreadProcessId(hwnd)
                    proc = psutil.Process(pid)
                    if proc.name().lower() == process_name:
                        hwnds.append(hwnd)
                except Exception:
                    pass
        return True
        
    try:
        win32gui.EnumWindows(enum_window_callback, None)
    except Exception as e:
        logger.error(f"Error enumerating windows: {e}")
        
    return hwnds[0] if hwnds else None

def resolve_application(app_name_or_exe: str) -> Tuple[str, str, Optional[int]]:
    """
    Unified application resolution mechanism.
    Returns (canonical_process_name, absolute_executable_path, active_hwnd).
    """
    process_name = resolve_process_name(app_name_or_exe)
    exe_path = None
    if ":" in process_name:
        exe_path = process_name
    else:
        exe_path = find_executable_path(process_name) or process_name
        
    hwnd = get_hwnd_by_app_name(app_name_or_exe)
    return process_name, exe_path, hwnd

def open_application(app_name_or_exe: str, cmd_args: Optional[list] = None) -> bool:
    """
 Launces the application. Returns True on success, False otherwise.
 """
    _, exe_path, _ = resolve_application(app_name_or_exe)
    try:
        if cmd_args is None:
            logger.info(f"Executing: os.startfile('{exe_path}')")
            os.startfile(exe_path)
        else:
            logger.info(f"Executing: subprocess.Popen({cmd_args})")
            subprocess.Popen(cmd_args)
        return True
    except Exception as e:
        logger.error(f"Failed to open application '{app_name_or_exe}': {e}")
        return False

def close_application(app_name_or_exe: str) -> bool:
    """
    Closes all processes matching the application name. Returns True on success.
    If the target is Windows Settings, gracefully closes its window instead of terminating.
    """
    logger.info("Closing application...")
    process_name, _, hwnd = resolve_application(app_name_or_exe)
    
    # 1. Detect when the target application is Settings
    if process_name == "ms-settings:":
        if hwnd:
            try:
                # 4. Close the window gracefully using WM_CLOSE
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                logger.info("Application closed successfully.")
                return True
            except Exception as e:
                logger.error(f"Failed to gracefully close Settings window: {e}")
                return False
        # 5. If no Settings window exists, return False.
        logger.info("Application not running.")
        return False

    # 6. Keep existing close behavior unchanged for Chrome, Edge, Notepad, VS Code, Calculator, Explorer, Firefox, Brave and Opera.
    target_lower = process_name.lower().strip()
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

def focus_application(app_name_or_exe: str) -> bool:
    """
 Focuses the application window. Returns True on success.
 """
    _, _, hwnd = resolve_application(app_name_or_exe)
    if hwnd:
        try:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            try:
                app = Application().connect(handle=hwnd)
                app.window(handle=hwnd).set_focus()
                logger.info(f"Focused application window via pywinauto: '{app_name_or_exe}'")
                return True
            except Exception:
                win32gui.SetForegroundWindow(hwnd)
                logger.info(f"Focused application window via win32gui fallback: '{app_name_or_exe}'")
                return True
        except Exception as e:
            logger.error(f"Failed to focus application '{app_name_or_exe}': {e}")
    return False

def minimize_application(app_name_or_exe: str) -> bool:
    """
 Minimizes the application window. Returns True on success.
 """
    _, _, hwnd = resolve_application(app_name_or_exe)
    if hwnd:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            logger.info(f"Successfully minimized window for app: '{app_name_or_exe}'")
            return True
        except Exception as e:
            logger.error(f"Failed to minimize application '{app_name_or_exe}': {e}")
    return False

def maximize_application(app_name_or_exe: str) -> bool:
    """
 Maximizes the application window. Returns True on success.
 """
    _, _, hwnd = resolve_application(app_name_or_exe)
    if hwnd:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            logger.info(f"Successfully maximized window for app: '{app_name_or_exe}'")
            return True
        except Exception as e:
            logger.error(f"Failed to maximize application '{app_name_or_exe}': {e}")
    return False

def restore_application(app_name_or_exe: str) -> bool:
    """
 Restores the application window. Returns True on success.
 """
    _, _, hwnd = resolve_application(app_name_or_exe)
    if hwnd:
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            logger.info(f"Successfully restored window for app: '{app_name_or_exe}'")
            return True
        except Exception as e:
            logger.error(f"Failed to restore application '{app_name_or_exe}': {e}")
    return False

def is_running(app_name_or_exe: str) -> bool:
    """
 Returns True if the application is currently running, False otherwise.
 """
    process_name, _, _ = resolve_application(app_name_or_exe)
    target_lower = process_name.lower().strip()
    
    target_names = {target_lower}
    if target_lower == "calc.exe":
        target_names.update(["calculator.exe", "calculatorapp.exe"])
    elif target_lower == "code.exe":
        target_names.add("code.exe")
    elif target_lower == "msedge.exe":
        target_names.add("edge.exe")

    for proc in psutil.process_iter(['name']):
        try:
            name = proc.info['name']
            if name and name.lower() in target_names:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False

def list_running_applications() -> List[str]:
    """
 Lists titles of all visible application windows.
 """
    titles = []
    try:
        for w in gw.getAllWindows():
            if w.title and w.title.strip():
                titles.append(w.title)
    except Exception as e:
        logger.error(f"Failed to list running applications: {e}")
    return titles
