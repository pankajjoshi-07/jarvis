"""
Aegis AI - Wake Word Detection Service Test (openWakeWord).
Loads the WakeWordService using openWakeWord and verifies the "Hey Jarvis" trigger.
"""

import time
from app.voice import WakeWordService, TTSService, get_voice_logger

logger = get_voice_logger()
tts_service = None
service = None

def on_wake_word_detected():
    logger.info("====================================")
    logger.info(">>> WAKE WORD DETECTED: 'Hey Jarvis' (Aegis proxy)")
    logger.info(">>> RESPONSE: 'Yes?'")
    logger.info("====================================")
    
    # Stop wake-word recording immediately to release PyAudio bounds
    if service:
        service.stop_listening()
        
    if tts_service:
        tts_service.speak("Yes?", block=True)
        
    # Re-enable listening after TTS playback completes
    if service:
        service.start_listening(on_wake_word_detected)

def main():
    global tts_service, service
    logger.info("Starting openWakeWord WakeWordService testing...")
    
    # Initialize TTS and service
    tts_service = TTSService()
    tts_service._lazy_load_voice()
    service = WakeWordService(rms_threshold=0.015, silence_duration_limit=0.8)
    
    logger.info("Invoking start_listening(). Speak 'Hey Jarvis' to wake up the service.")
    service.start_listening(on_wake_word_detected)
    
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt detected. Terminating wake word listener...")
        service.stop_listening()
        logger.info("WakeWordService successfully shut down.")

if __name__ == "__main__":
    main()
