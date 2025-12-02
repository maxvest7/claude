#!/usr/bin/env python3
"""
Medical Dictation Tool for macOS
High-accuracy speech-to-text with real-time transcription using Whisper
Activated/Deactivated with Option+Option hotkey
"""

import threading
import queue
import time
import tkinter as tk
from tkinter import ttk
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
from pynput import keyboard
from pynput.keyboard import Key, Controller
import sys
import warnings
warnings.filterwarnings("ignore")

class MedicalDictation:
    def __init__(self):
        # Configuration
        self.sample_rate = 16000  # Whisper requires 16kHz
        self.channels = 1
        self.dtype = np.float32

        # State management
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.text_queue = queue.Queue()
        self.audio_buffer = []
        self.current_option_keys = set()
        self.last_option_press = 0
        self.double_tap_timeout = 0.3  # 300ms window for double tap

        # Initialize Whisper model (large-v3 for best accuracy)
        print("Loading Whisper model (this may take a minute)...")
        self.model = WhisperModel(
            "large-v3",
            device="cpu",  # Use "cuda" if NVIDIA GPU available
            compute_type="int8",  # Optimized for speed while maintaining accuracy
            cpu_threads=4,
            num_workers=4
        )
        print("Model loaded successfully!")

        # Keyboard controller for text insertion
        self.keyboard_controller = Controller()

        # Create GUI
        self.create_gui()

        # Start background threads
        self.audio_thread = None
        self.processing_thread = threading.Thread(target=self.process_audio, daemon=True)
        self.processing_thread.start()

        self.text_insertion_thread = threading.Thread(target=self.insert_text_worker, daemon=True)
        self.text_insertion_thread.start()

        # Start hotkey listener
        self.listener = keyboard.Listener(
            on_press=self.on_key_press,
            on_release=self.on_key_release
        )
        self.listener.start()

        print("Medical Dictation ready! Press Option+Option to start/stop recording.")

    def create_gui(self):
        """Create floating status indicator window"""
        self.root = tk.Tk()
        self.root.title("Medical Dictation")

        # Make window float on top and frameless
        self.root.attributes('-topmost', True)
        self.root.overrideredirect(True)

        # Position at top right
        window_width = 200
        window_height = 80
        screen_width = self.root.winfo_screenwidth()
        x = screen_width - window_width - 20
        y = 20
        self.root.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # Create draggable frame
        self.frame = tk.Frame(self.root, bg='#ff4444', bd=2, relief=tk.RAISED)
        self.frame.pack(fill=tk.BOTH, expand=True)

        # Status label
        self.status_label = tk.Label(
            self.frame,
            text="INACTIVE",
            font=("Helvetica", 16, "bold"),
            bg='#ff4444',
            fg='white'
        )
        self.status_label.pack(pady=5)

        # Info label
        self.info_label = tk.Label(
            self.frame,
            text="Option+Option\nto activate",
            font=("Helvetica", 9),
            bg='#ff4444',
            fg='white'
        )
        self.info_label.pack()

        # Make window draggable
        self.frame.bind('<Button-1>', self.start_drag)
        self.frame.bind('<B1-Motion>', self.on_drag)
        self.status_label.bind('<Button-1>', self.start_drag)
        self.status_label.bind('<B1-Motion>', self.on_drag)
        self.info_label.bind('<Button-1>', self.start_drag)
        self.info_label.bind('<B1-Motion>', self.on_drag)

        # Close button (small X in corner)
        close_btn = tk.Label(
            self.frame,
            text="×",
            font=("Helvetica", 16, "bold"),
            bg='#ff4444',
            fg='white',
            cursor='hand2'
        )
        close_btn.place(relx=1.0, x=-20, y=5)
        close_btn.bind('<Button-1>', lambda e: self.shutdown())

    def start_drag(self, event):
        """Start dragging the window"""
        self.drag_x = event.x
        self.drag_y = event.y

    def on_drag(self, event):
        """Handle window dragging"""
        x = self.root.winfo_x() + event.x - self.drag_x
        y = self.root.winfo_y() + event.y - self.drag_y
        self.root.geometry(f'+{x}+{y}')

    def update_status(self, active):
        """Update GUI status indicator"""
        if active:
            self.frame.config(bg='#44ff44')
            self.status_label.config(text="RECORDING", bg='#44ff44', fg='black')
            self.info_label.config(text="Listening...", bg='#44ff44', fg='black')
        else:
            self.frame.config(bg='#ff4444')
            self.status_label.config(text="INACTIVE", bg='#ff4444', fg='white')
            self.info_label.config(text="Option+Option\nto activate", bg='#ff4444', fg='white')

    def on_key_press(self, key):
        """Handle key press events"""
        try:
            # Detect Option/Alt key (both left and right)
            if key in [Key.alt_l, Key.alt_r, Key.alt, Key.alt_gr]:
                current_time = time.time()

                # Check if this is a double tap
                if len(self.current_option_keys) == 0:
                    if current_time - self.last_option_press < self.double_tap_timeout:
                        # Double tap detected!
                        self.toggle_recording()
                    self.last_option_press = current_time

                self.current_option_keys.add(key)
        except AttributeError:
            pass

    def on_key_release(self, key):
        """Handle key release events"""
        try:
            if key in [Key.alt_l, Key.alt_r, Key.alt, Key.alt_gr]:
                self.current_option_keys.discard(key)
        except AttributeError:
            pass

    def toggle_recording(self):
        """Toggle recording state"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        """Start audio recording"""
        if self.is_recording:
            return

        print("Starting recording...")
        self.is_recording = True
        self.audio_buffer = []
        self.update_status(True)

        # Start audio recording thread
        self.audio_thread = threading.Thread(target=self.record_audio, daemon=True)
        self.audio_thread.start()

    def stop_recording(self):
        """Stop audio recording and process final buffer"""
        if not self.is_recording:
            return

        print("Stopping recording...")
        self.is_recording = False
        self.update_status(False)

        # Process any remaining audio
        if len(self.audio_buffer) > 0:
            final_audio = np.concatenate(self.audio_buffer)
            self.audio_queue.put(final_audio)
            self.audio_buffer = []

    def record_audio(self):
        """Record audio in chunks"""
        chunk_duration = 0.5  # 500ms chunks for responsive feel
        chunk_samples = int(self.sample_rate * chunk_duration)

        def audio_callback(indata, frames, time_info, status):
            if status:
                print(f"Audio status: {status}")
            if self.is_recording:
                # Copy audio data
                audio_chunk = indata.copy().flatten()
                self.audio_buffer.append(audio_chunk)

                # Process in ~2 second chunks for better accuracy
                if len(self.audio_buffer) >= 4:  # 4 * 0.5s = 2s
                    audio_data = np.concatenate(self.audio_buffer)
                    self.audio_queue.put(audio_data)
                    self.audio_buffer = []

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                blocksize=chunk_samples,
                callback=audio_callback
            ):
                while self.is_recording:
                    time.sleep(0.1)
        except Exception as e:
            print(f"Audio recording error: {e}")
            self.is_recording = False
            self.update_status(False)

    def process_audio(self):
        """Process audio chunks with Whisper"""
        while True:
            try:
                audio_data = self.audio_queue.get()

                if len(audio_data) < self.sample_rate * 0.5:  # Skip if less than 0.5s
                    continue

                # Normalize audio
                audio_data = audio_data.astype(np.float32)
                if np.abs(audio_data).max() > 0:
                    audio_data = audio_data / np.abs(audio_data).max()

                # Transcribe with Whisper
                segments, info = self.model.transcribe(
                    audio_data,
                    language="en",
                    task="transcribe",
                    beam_size=5,
                    best_of=5,
                    temperature=0.0,
                    vad_filter=True,  # Voice activity detection
                    vad_parameters=dict(
                        threshold=0.5,
                        min_speech_duration_ms=250,
                        min_silence_duration_ms=500
                    ),
                    condition_on_previous_text=True,  # Better context
                    initial_prompt="This is a medical transcription. Include proper punctuation and capitalization."
                )

                # Collect all text from segments
                full_text = ""
                for segment in segments:
                    text = segment.text.strip()
                    if text:
                        full_text += text + " "

                if full_text.strip():
                    # Post-process text
                    processed_text = self.post_process_text(full_text.strip())
                    self.text_queue.put(processed_text)
                    print(f"Transcribed: {processed_text}")

            except Exception as e:
                print(f"Processing error: {e}")
                import traceback
                traceback.print_exc()

    def post_process_text(self, text):
        """Post-process transcribed text for better formatting"""
        # Ensure first letter is capitalized
        if text and text[0].islower():
            text = text[0].upper() + text[1:]

        # Add space before punctuation marks where needed
        # (Whisper usually handles this well, but just in case)

        # Ensure punctuation at the end if it's a complete sentence
        if text and text[-1] not in '.!?,:;':
            # Don't auto-add period for medical terms or incomplete phrases
            pass

        return text

    def insert_text_worker(self):
        """Worker thread to insert text at cursor position"""
        while True:
            try:
                text = self.text_queue.get()

                # Small delay to ensure cursor is ready
                time.sleep(0.05)

                # Type the text character by character for reliability
                # Using type() method is more reliable than paste on macOS
                for char in text:
                    self.keyboard_controller.type(char)
                    time.sleep(0.001)  # Small delay between chars for stability

                # Add a space after the text
                self.keyboard_controller.type(' ')

            except Exception as e:
                print(f"Text insertion error: {e}")
                import traceback
                traceback.print_exc()

    def shutdown(self):
        """Clean shutdown"""
        print("Shutting down...")
        self.is_recording = False
        if self.listener:
            self.listener.stop()
        self.root.quit()
        sys.exit(0)

    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.shutdown()

def main():
    """Main entry point"""
    print("=" * 60)
    print("Medical Dictation Tool")
    print("=" * 60)
    print()
    print("Instructions:")
    print("1. Position your cursor where you want text to appear")
    print("2. Press Option+Option to START recording")
    print("3. Speak clearly into your microphone")
    print("4. Press Option+Option to STOP recording")
    print("5. The transcription will complete and insert automatically")
    print()
    print("Note: First run will download the Whisper model (~3GB)")
    print()

    try:
        app = MedicalDictation()
        app.run()
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
