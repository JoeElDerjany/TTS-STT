import subprocess
import os
import tempfile
import time
import winsound

# Paths
PIPER_PATH = os.path.join(os.getcwd(), "piper.exe")
MODEL_PATH = os.path.join(os.getcwd(), "models", "en_US-lessac-medium.onnx")
OUTPUT_WAV = os.path.join(tempfile.gettempdir(), "test.wav")

# Text to speak
TEXT = "Hello world"

# Run Piper
subprocess.run(
    [PIPER_PATH, "-m", MODEL_PATH, "-f", OUTPUT_WAV],
    input=TEXT,
    text=True,
    check=True
)

# Wait until file exists
timeout = 5
start = time.time()
while not os.path.exists(OUTPUT_WAV):
    if time.time() - start > timeout:
        raise FileNotFoundError(f"{OUTPUT_WAV} was not created by Piper.")
    time.sleep(0.1)

# Play WAV
winsound.PlaySound(OUTPUT_WAV, winsound.SND_FILENAME)
print("Piper is working!")