"""
Aegis AI - Conversation Flow Manager Test Launcher (openWakeWord).
Verifies the complete cycle: openWakeWord trigger -> synthesis answer -> command listening -> Silero VAD -> speech transcription.
"""

import time
from app.voice import ConversationManager, get_voice_logger

logger = get_voice_logger()

def on_command_transcribed(command_text: str):
    logger.info("====================================")
    logger.info(f">>> USER COMMAND RECOGNIZED: '{command_text}'")
    logger.info("====================================")
    print(f"Recognized text: {command_text}")

def main():
    logger.info("Starting ConversationManager testing (openWakeWord + Silero VAD)...")
    
    # Initialize conversation loop (5 seconds listening timeout)
    manager = ConversationManager(
        rms_threshold=0.015,
        silence_duration_limit=0.8,
        command_timeout_sec=8.0
    )
    
    logger.info("Invoking start(). Voice control pipeline active.")
    logger.info("Test Step 1: Speak 'Hey Jarvis' to wake up the system.")
    logger.info("Test Step 2: Once it replies [TTS Output]: 'Yes?', speak your command within 5 seconds.")
    logger.info("Test Step 3: Speak nothing after 'Yes?' to check the 5-second listening timeout recovery.")
    logger.info("Press Ctrl+C to terminate test.")
    
    manager.start(on_command_transcribed)
    
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt detected. Shutting down ConversationManager...")
        manager.stop()
        logger.info("ConversationManager shut down successfully.")

if __name__ == "__main__":
    main()
