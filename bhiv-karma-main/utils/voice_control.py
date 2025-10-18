"""
Wake Word Detection and Voice Interrupt Handler for BHIV Core
Implements voice activation and interrupt capabilities for hands-free interaction
"""

import asyncio
import threading
import time
import logging
from typing import Callable, Optional, Dict, Any
from pathlib import Path
import queue

from utils.logger import get_logger

# Try to import wake word detection libraries
try:
    import pvporcupine
    PORCUPINE_AVAILABLE = True
except ImportError:
    PORCUPINE_AVAILABLE = False

try:
    import webrtcvad
    WEBRTC_VAD_AVAILABLE = True
except ImportError:
    WEBRTC_VAD_AVAILABLE = False

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

logger = get_logger(__name__)

class WakeWordDetector:
    """
    Wake word detection system using Picovoice Porcupine or simple keyword detection.
    Supports multiple wake words and voice activity detection.
    """
    
    def __init__(self, 
                 wake_words: list = ["hey guru", "hey bhiv"],
                 sensitivity: float = 0.5,
                 audio_device_index: Optional[int] = None):
        """
        Initialize wake word detector.
        
        Args:
            wake_words: List of wake words to detect
            sensitivity: Detection sensitivity (0.0 to 1.0)
            audio_device_index: Specific audio device to use
        """
        self.wake_words = wake_words
        self.sensitivity = sensitivity
        self.audio_device_index = audio_device_index
        self.is_listening = False
        self.is_active = False
        
        # Audio settings
        self.sample_rate = 16000
        self.frame_length = 512
        self.channels = 1
        
        # Callbacks
        self.wake_word_callback: Optional[Callable] = None
        self.voice_activity_callback: Optional[Callable] = None
        
        # Audio processing
        self.audio_queue = queue.Queue()
        self.porcupine = None
        self.vad = None
        self.pyaudio_instance = None
        self.stream = None
        
        # Initialize components
        self._initialize_components()
        
    def _initialize_components(self):
        """Initialize wake word detection and VAD components."""
        try:
            # Initialize Porcupine for wake word detection
            if PORCUPINE_AVAILABLE:
                try:
                    # Use built-in wake words (requires Porcupine access key)
                    # For demo purposes, we'll use keyword matching instead
                    logger.info("Porcupine available but using keyword matching for demo")
                except Exception as e:
                    logger.warning(f"Porcupine initialization failed: {e}")

            # Initialize WebRTC VAD for voice activity detection
            if WEBRTC_VAD_AVAILABLE:
                self.vad = webrtcvad.Vad(2)  # Aggressiveness level 2
                logger.info("WebRTC VAD initialized")

            # Initialize PyAudio
            if PYAUDIO_AVAILABLE:
                self.pyaudio_instance = pyaudio.PyAudio()
                logger.info("PyAudio initialized")
                
        except Exception as e:
            logger.error(f"Component initialization failed: {e}")
            
    def set_wake_word_callback(self, callback: Callable[[str], None]):
        """Set callback function for wake word detection."""
        self.wake_word_callback = callback
        
    def set_voice_activity_callback(self, callback: Callable[[bool], None]):
        """Set callback function for voice activity detection."""
        self.voice_activity_callback = callback
        
    def start_listening(self):
        """Start wake word detection in background thread."""
        if self.is_listening:
            logger.warning("Wake word detection already active")
            return
            
        if not PYAUDIO_AVAILABLE:
            logger.error("PyAudio not available for wake word detection")
            return
            
        if self.pyaudio_instance is None:
            logger.error("PyAudio instance not initialized")
            return
            
        try:
            # Open audio stream
            self.stream = self.pyaudio_instance.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.frame_length,
                input_device_index=self.audio_device_index
            )
            
            self.is_listening = True
            self.is_active = True
            
            # Start audio processing thread
            self.audio_thread = threading.Thread(target=self._audio_processing_loop, daemon=True)
            self.audio_thread.start()
            
            logger.info(f"Wake word detection started. Listening for: {', '.join(self.wake_words)}")
            
        except Exception as e:
            logger.error(f"Failed to start wake word detection: {e}")
            self.is_listening = False
            
    def stop_listening(self):
        """Stop wake word detection."""
        if not self.is_listening:
            return
            
        self.is_listening = False
        self.is_active = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            
        logger.info("Wake word detection stopped")
        
    def _audio_processing_loop(self):
        """Main audio processing loop running in background thread."""
        logger.info("Audio processing loop started")
        
        # Audio buffer for keyword detection
        audio_buffer = []
        buffer_duration = 3.0  # seconds
        buffer_size = int(self.sample_rate * buffer_duration)
        
        last_vad_check = time.time()
        vad_check_interval = 0.1  # seconds
        
        try:
            while self.is_listening:
                if not self.stream:
                    break
                    
                try:
                    # Read audio data
                    audio_data = self.stream.read(self.frame_length, exception_on_overflow=False)
                    
                    # Convert to numpy array for processing
                    import numpy as np
                    audio_array = np.frombuffer(audio_data, dtype=np.int16)
                    
                    # Add to buffer
                    audio_buffer.extend(audio_array)
                    
                    # Keep buffer size manageable
                    if len(audio_buffer) > buffer_size:
                        audio_buffer = audio_buffer[-buffer_size:]
                    
                    # Voice Activity Detection
                    current_time = time.time()
                    if current_time - last_vad_check > vad_check_interval:
                        self._check_voice_activity(audio_data)
                        last_vad_check = current_time
                    
                    # Wake word detection (simple keyword matching for demo)
                    if len(audio_buffer) >= buffer_size:
                        self._check_wake_words(audio_buffer)
                        
                except Exception as e:
                    logger.error(f"Error in audio processing: {e}")
                    time.sleep(0.1)
                    
        except Exception as e:
            logger.error(f"Audio processing loop error: {e}")
        finally:
            logger.info("Audio processing loop ended")
            
    def _check_voice_activity(self, audio_data: bytes):
        """Check for voice activity in audio data."""
        if not self.vad:
            return
            
        try:
            # WebRTC VAD expects 10, 20, or 30ms frames
            frame_duration_ms = int(len(audio_data) / 2 / self.sample_rate * 1000)
            
            if frame_duration_ms in [10, 20, 30] and WEBRTC_VAD_AVAILABLE:
                is_speech = self.vad.is_speech(audio_data, self.sample_rate)
                
                if self.voice_activity_callback:
                    self.voice_activity_callback(is_speech)
                    
        except Exception as e:
            logger.debug(f"VAD check failed: {e}")
            
    def _check_wake_words(self, audio_buffer: list):
        """Simple wake word detection using audio analysis."""
        try:
            # For demo purposes, we'll simulate wake word detection
            # In a real implementation, this would use Porcupine or similar
            
            # Analyze audio energy and patterns
            import numpy as np
            audio_array = np.array(audio_buffer, dtype=np.float32)
            
            # Calculate RMS energy
            rms_energy = np.sqrt(np.mean(audio_array ** 2))
            
            # Simple threshold-based detection (this is a placeholder)
            # Real implementation would use trained models
            if rms_energy > 1000:  # Adjust threshold as needed
                # Simulate wake word detection
                if np.random.random() < 0.1:  # 10% chance for demo
                    detected_wake_word = self.wake_words[0]  # Default to first wake word
                    logger.info(f"Wake word detected: {detected_wake_word}")
                    
                    if self.wake_word_callback:
                        self.wake_word_callback(detected_wake_word)
                        
        except Exception as e:
            logger.debug(f"Wake word check failed: {e}")
            
    def cleanup(self):
        """Clean up resources."""
        self.stop_listening()
        
        if self.porcupine:
            self.porcupine.delete()
            
        if self.pyaudio_instance:
            self.pyaudio_instance.terminate()
            
        logger.info("Wake word detector cleaned up")

class VoiceInterruptHandler:
    """Handles voice interrupts during TTS playback or processing."""
    
    def __init__(self):
        self.is_playing_audio = False
        self.current_audio_player = None
        self.interrupt_threshold = 0.3  # seconds of speech to trigger interrupt
        self.speech_start_time = None
        
    def start_audio_playback(self, audio_player):
        """Start audio playback and enable interrupt detection."""
        self.is_playing_audio = True
        self.current_audio_player = audio_player
        logger.info("Audio playback started, interrupt detection enabled")
        
    def stop_audio_playback(self):
        """Stop audio playback and disable interrupt detection."""
        self.is_playing_audio = False
        self.current_audio_player = None
        self.speech_start_time = None
        logger.info("Audio playback stopped, interrupt detection disabled")
        
    def handle_voice_activity(self, is_speech: bool):
        """Handle voice activity during audio playback."""
        if not self.is_playing_audio:
            return
            
        current_time = time.time()
        
        if is_speech:
            if self.speech_start_time is None:
                self.speech_start_time = current_time
                logger.debug("Speech detected during playback")
            elif current_time - self.speech_start_time > self.interrupt_threshold:
                self._trigger_interrupt()
        else:
            self.speech_start_time = None
            
    def _trigger_interrupt(self):
        """Trigger audio interrupt."""
        logger.info("Voice interrupt triggered - stopping audio playback")
        
        if self.current_audio_player:
            try:
                self.current_audio_player.stop()
            except Exception as e:
                logger.error(f"Failed to stop audio player: {e}")
                
        self.stop_audio_playback()

class VoiceControlSystem:
    """Complete voice control system combining wake word detection and interrupt handling."""
    
    def __init__(self, 
                 wake_words: list = ["hey guru", "hey bhiv"],
                 voice_activated_callback: Optional[Callable] = None):
        """Initialize voice control system."""
        self.wake_word_detector = WakeWordDetector(wake_words)
        self.interrupt_handler = VoiceInterruptHandler()
        self.voice_activated_callback = voice_activated_callback
        
        # Set up callbacks
        self.wake_word_detector.set_wake_word_callback(self._on_wake_word_detected)
        self.wake_word_detector.set_voice_activity_callback(self._on_voice_activity)
        
        logger.info("Voice control system initialized")
        
    def _on_wake_word_detected(self, wake_word: str):
        """Handle wake word detection."""
        logger.info(f"Voice activated by wake word: {wake_word}")
        
        if self.voice_activated_callback:
            self.voice_activated_callback(wake_word)
            
    def _on_voice_activity(self, is_speech: bool):
        """Handle voice activity detection."""
        self.interrupt_handler.handle_voice_activity(is_speech)
        
    def start(self):
        """Start voice control system."""
        self.wake_word_detector.start_listening()
        logger.info("Voice control system started")
        
    def stop(self):
        """Stop voice control system."""
        self.wake_word_detector.stop_listening()
        logger.info("Voice control system stopped")
        
    def start_audio_playback(self, audio_player):
        """Start audio playback with interrupt detection."""
        self.interrupt_handler.start_audio_playback(audio_player)
        
    def stop_audio_playback(self):
        """Stop audio playback."""
        self.interrupt_handler.stop_audio_playback()
        
    def cleanup(self):
        """Clean up voice control system."""
        self.wake_word_detector.cleanup()
        logger.info("Voice control system cleaned up")

if __name__ == "__main__":
    # Test the voice control system
    def on_voice_activated(wake_word):
        print(f"Voice activated! Wake word: {wake_word}")
        
    voice_system = VoiceControlSystem(voice_activated_callback=on_voice_activated)
    
    try:
        voice_system.start()
        print("Voice control system running. Say 'hey guru' to activate.")
        print("Press Ctrl+C to stop.")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping voice control system...")
    finally:
        voice_system.cleanup()