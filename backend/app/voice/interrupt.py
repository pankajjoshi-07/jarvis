"""
Aegis AI User Speech Interrupt Detector.
Triggers immediate speech output halts when user starts talking.
"""


class SpeechInterruptDetector:
    """
    Monitors client sockets and shuts down audio output channels during user barge-in events.
    """

    def trigger_playback_halt(self) -> None:
        """
        Signals the audio service execution engine to clear voice playback cues.
        """
        pass
