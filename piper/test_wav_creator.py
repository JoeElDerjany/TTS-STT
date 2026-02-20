import pyttsx3
import os

# Initialize TTS engine
engine = pyttsx3.init()

# Output file path
output_wav = os.path.join(os.getcwd(), "test.wav")

# Set properties (optional)
engine.setProperty('rate', 150)   # Speech rate
engine.setProperty('volume', 1.0) # Volume 0-1

# Save "Hello world" to WAV
engine.save_to_file("Hello world", output_wav)
engine.runAndWait()

print(f"Generated {output_wav}")