import os
import subprocess
from datetime import datetime

from app import BASE_DIR, PIPER_MODEL, PIPER_PATH, download_piper_model

RECORDINGS_DIR = os.path.join(BASE_DIR, "recordings")


def save_with_piper(text):
    os.makedirs(RECORDINGS_DIR, exist_ok=True)
    filename = datetime.now().strftime("reading_%Y%m%d_%H%M%S_%f.wav")
    output_wav = os.path.join(RECORDINGS_DIR, filename)
    subprocess.run([
        PIPER_PATH,
        "-m", PIPER_MODEL,
        "-f", output_wav
    ], input=text, text=True, check=True)
    return output_wav


if __name__ == "__main__":
    print("Enter text to speak. Type .done on its own line when finished:")
    text_lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == ".done":
            break
        text_lines.append(line)

    text = "\n".join(text_lines)
    if text.strip():
        download_piper_model()
        output_wav = save_with_piper(text)
        print(f"Audio saved to: {output_wav}")
    else:
        print("No text entered.")