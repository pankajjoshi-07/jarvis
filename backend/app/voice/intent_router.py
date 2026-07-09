"""
Aegis AI Voice Intent Router.
Parses speech transcriptions and classifies their intent using rule-based criteria.
"""

import re
from enum import Enum
from typing import Optional
from app.voice.logger import get_voice_logger

logger = get_voice_logger()

class Intent(Enum):
    SYSTEM_COMMAND = "system_command"
    BROWSER_SEARCH = "browser_search"
    BROWSER_AUTOMATION = "browser_automation"
    DESKTOP_CONTROL = "desktop_control"
    AI_CHAT = "ai_chat"
    FILE_OPERATION = "file_operation"
    VISION = "vision"
    UNKNOWN = "unknown"

class IntentResult:
    """Holds the intent classification output details."""
    def __init__(self, intent: Intent, match_score: float, reason: Optional[str] = None):
        self.intent = intent
        self.match_score = match_score
        self.reason = reason

    def __repr__(self) -> str:
        return f"IntentResult(intent={self.intent.name}, match_score={self.match_score:.2f}, reason='{self.reason}')"

# Preprocessing sets and list parameters
FILLER_WORDS = {
    "please", "could", "can", "would", "kindly",
    "you", "me", "the", "a", "an", "now"
}

FILE_KEYWORDS = [
    "delete file", "remove file", "create file", "make file",
    "new folder", "create folder", "delete folder", "remove folder",
    "copy file", "move file", "rename file", "save file", "write file"
]

SYSTEM_KEYWORDS = [
    "open", "launch", "start", "run", "close", "shutdown", "restart",
    "sleep", "lock", "reboot", "power off", "turn off",
    "notepad", "calc", "calculator", "vscode", "settings", "control panel"
]

SEARCH_KEYWORDS = [
    "search", "find", "lookup", "google", "web search", "browse"
]

CHAT_KEYWORDS = [
    "what", "who", "why", "how", "when", "where", "explain", "tell",
    "define", "chat", "say", "hello", "hi", "hey"
]

VISION_KEYWORDS = [
    "on my screen", "on screen", "read this error", "read the error",
    "describe this window", "describe the window", "describe my window",
    "looking at", "what am i looking", "what is on my screen", "explain my screen",
    "whats on my screen", "read screen", "describe screen"
]

def clean_text(text: str) -> str:
    """Strips common filler words from the input speech transcription."""
    words = text.strip().lower().split()
    cleaned_words = [w for w in words if w not in FILLER_WORDS]
    return " ".join(cleaned_words)

def classify_intent_result(text: str) -> IntentResult:
    """
    Evaluates transcript text and returns IntentResult containing Intent, match score,
    and a short reason for classification. Handles ambiguous and weak inputs.
    """
    if not text:
        return IntentResult(Intent.UNKNOWN, 0.0, "Empty input text")

    cleaned = clean_text(text)
    if not cleaned:
        return IntentResult(Intent.UNKNOWN, 0.0, "Input contains only filler words")

    file_score = 0.0
    file_reason = ""
    system_score = 0.0
    system_reason = ""
    search_score = 0.0
    search_reason = ""
    chat_score = 0.0
    chat_reason = ""
    is_chat_suppressed = False

    # 1. FILE_OPERATION
    matched_file_kw = next((kw for kw in FILE_KEYWORDS if kw in cleaned), None)
    if matched_file_kw:
        file_score = 0.98
        file_reason = f"Matched file keyword '{matched_file_kw}'"
    else:
        matched_file_verb = next((word for word in ["delete", "remove", "create", "copy", "move", "rename"] if word in cleaned.split()), None)
        if matched_file_verb:
            file_score = 0.60
            file_reason = f"Matched potential file verb '{matched_file_verb}' without 'file' or 'folder' qualifier"

    # 2. SYSTEM_COMMAND
    matched_app = next((app for app in ["notepad", "calculator", "calc", "vscode", "settings", "control panel", "explorer", "google chrome", "chrome", "microsoft edge", "edge", "firefox", "brave", "opera"] if app in cleaned), None)
    matched_sys_verb = next((verb for verb in ["open", "launch", "start", "run", "close"] if verb in cleaned.split()), None)
    matched_power_verb = next((verb for verb in ["shutdown", "restart", "sleep", "lock", "reboot", "power off", "turn off"] if verb in cleaned), None)

    if matched_power_verb:
        system_score = 0.98
        system_reason = f"Matched power keyword '{matched_power_verb}'"
    elif matched_app and matched_sys_verb:
        system_score = 0.98
        system_reason = f"Matched app '{matched_app}' and system verb '{matched_sys_verb}'"
    elif matched_app:
        system_score = 0.90
        system_reason = f"Matched app '{matched_app}'"
    elif matched_sys_verb:
        system_score = 0.70
        system_reason = f"Matched system verb '{matched_sys_verb}'"

    # 3. BROWSER_SEARCH
    matched_search_verb = next((verb for verb in ["search", "find", "lookup", "google", "browse"] if verb in cleaned.split()), None)
    matched_search_indicator = next((ind for ind in ["search for", "find out", "look up", "latest", "news", "online", "current", "weather"] if ind in cleaned), None)

    if matched_search_verb and matched_search_indicator:
        search_score = 0.95
        search_reason = f"Matched search verb '{matched_search_verb}' and search indicator '{matched_search_indicator}'"
        is_chat_suppressed = True
    elif matched_search_verb:
        words = cleaned.split()
        if len(words) <= 2:
            search_score = 0.75
            chat_score = 0.70
            search_reason = f"Matched short search query verb '{matched_search_verb}'"
            chat_reason = f"Matched short search query word '{matched_search_verb}'"
        else:
            search_score = 0.90
            search_reason = f"Matched search verb '{matched_search_verb}'"
    elif matched_search_indicator:
        search_score = 0.95
        search_reason = f"Matched search indicator '{matched_search_indicator}'"
        is_chat_suppressed = True

    # 5. BROWSER_AUTOMATION
    browser_auto_score = 0.0
    browser_auto_reason = ""
    auto_patterns = [
        r'^search\s+youtube\s+for\s+(.+)$',
        r'^search\s+github\s+for\s+(.+)$',
        r'^search\s+for\s+(.+)$',
        r'^search\s+(.+)$',
        r'^open\s+youtube$',
        r'^open\s+google$',
        r'^open\s+github$',
        r'^new\s+tab$',
        r'^close\s+tab$',
        r'^refresh$',
        r'^back$',
        r'^forward$'
    ]
    matched_pattern = next((p for p in auto_patterns if re.match(p, cleaned, re.IGNORECASE) or re.match(p, text.lower().strip(), re.IGNORECASE)), None)
    if matched_pattern:
        browser_auto_score = 0.99
        browser_auto_reason = f"Matched browser automation pattern '{matched_pattern}'"

    # 6. VISION
    vision_score = 0.0
    vision_reason = ""
    matched_vision = next((kw for kw in VISION_KEYWORDS if kw in cleaned or kw in text.lower()), None)
    if matched_vision:
        vision_score = 0.96
        vision_reason = f"Matched vision keyword/phrase '{matched_vision}'"

    # 5. AI_CHAT
    matched_question = next((q for q in ["what", "who", "why", "how", "when", "where", "explain", "tell", "define"] if cleaned.startswith(q)), None)
    matched_conversational = next((word for word in ["hello", "hi", "hey", "chat", "say"] if word in cleaned.split()), None)
    matched_chat_phrase = next((phrase for phrase in ["what is", "who is", "how to", "tell about"] if phrase in cleaned), None)

    # Calculate AI chat scores if not suppressed by browser search indicators or vision matches
    if not is_chat_suppressed and not matched_vision:
        if matched_question or matched_chat_phrase:
            chat_score = 0.92
            chat_reason = f"Matched question query or chat phrase"
        elif matched_conversational:
            chat_score = 0.85
            chat_reason = f"Matched conversational greeting '{matched_conversational}'"

    # Handle ambiguous generic verb adjustments
    if matched_sys_verb and not matched_app:
        system_score = 0.70
        search_score = 0.60
        system_reason = f"Matched system verb '{matched_sys_verb}' without specific app"
        search_reason = f"Matched potential search target following verb '{matched_sys_verb}'"

    # Suppress app/system matches if the query is explicitly conversational/chat/vision query
    if (matched_question or matched_chat_phrase or matched_vision) and not matched_sys_verb:
        system_score = 0.0
        system_reason = ""

    # Suppress browser automation if the command targets a Windows application/command
    if matched_app or matched_power_verb:
        browser_auto_score = 0.0

    # Suppress all other scores if a browser automation command matches
    if matched_pattern and browser_auto_score > 0.0:
        system_score = 0.0
        search_score = 0.0
        chat_score = 0.0
        vision_score = 0.0
        file_score = 0.0

    # 7. DESKTOP_CONTROL
    desktop_score = 0.0
    desktop_reason = ""
    desktop_verbs = ["minimize", "maximize", "restore", "focus"]
    matched_desktop_verb = next((v for v in desktop_verbs if v in cleaned.split()), None)
    matched_switch = "switch to" in cleaned or "switch to" in text.lower()

    if matched_desktop_verb:
        desktop_score = 0.97
        desktop_reason = f"Matched desktop window action '{matched_desktop_verb}'"
    elif matched_switch:
        desktop_score = 0.97
        desktop_reason = "Matched desktop window action 'switch to'"

    # Suppress all other scores if a desktop control command matches
    if (matched_desktop_verb or matched_switch) and desktop_score > 0.0:
        system_score = 0.0
        search_score = 0.0
        chat_score = 0.0
        vision_score = 0.0
        file_score = 0.0
        browser_auto_score = 0.0

    # Collect and sort scores
    scores = [
        (Intent.FILE_OPERATION, file_score, file_reason),
        (Intent.SYSTEM_COMMAND, system_score, system_reason),
        (Intent.BROWSER_SEARCH, search_score, search_reason),
        (Intent.BROWSER_AUTOMATION, browser_auto_score, browser_auto_reason),
        (Intent.DESKTOP_CONTROL, desktop_score, desktop_reason),
        (Intent.VISION, vision_score, vision_reason),
        (Intent.AI_CHAT, chat_score, chat_reason)
    ]

    priority_order = {
        Intent.FILE_OPERATION: 0,
        Intent.SYSTEM_COMMAND: 1,
        Intent.BROWSER_SEARCH: 2,
        Intent.BROWSER_AUTOMATION: 3,
        Intent.DESKTOP_CONTROL: 4,
        Intent.VISION: 5,
        Intent.AI_CHAT: 6
    }
    scores.sort(key=lambda x: (-x[1], priority_order[x[0]]))

    top_intent, top_score, top_reason = scores[0]
    second_intent, second_score, second_reason = scores[1]

    # Filter weak inputs
    if top_score < 0.40:
        final_intent = Intent.UNKNOWN
        final_score = 0.0
        final_reason = "Highest score below 0.40"
    # Ambiguity check
    elif (top_score - second_score) < 0.15:
        final_intent = Intent.UNKNOWN
        final_score = 0.0
        final_reason = f"Ambiguous between {top_intent.name} and {second_intent.name}"
    else:
        final_intent = top_intent
        final_score = top_score
        final_reason = top_reason

    # Log metrics
    logger.info(f"Original text: {text}")
    logger.info(f"Cleaned text: {cleaned}")
    logger.info(f"Detected intent: {final_intent.value}")
    logger.info(f"Match score: {final_score:.2f}")

    return IntentResult(final_intent, final_score, final_reason)

def classify_intent(text: str) -> Intent:
    """
    Backward-compatible method returning ONLY the matched Intent Enum.
    """
    res = classify_intent_result(text)
    return res.intent
