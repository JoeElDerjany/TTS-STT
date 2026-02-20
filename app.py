import os
import subprocess
import tempfile
import time
import urllib.request
import sounddevice as sd
from scipy.io.wavfile import write

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

#whisper.cpp Constants
WHISPER_DIR = os.path.join(BASE_DIR, "whisper.cpp")
WHISPER_PATH = os.path.join(WHISPER_DIR, "build", "bin", "Release", "whisper-cli.exe")
WHISPER_MODEL_DIR = os.path.join(WHISPER_DIR, "models")
WHISPER_MODEL = os.path.join(WHISPER_MODEL_DIR, "ggml-base.en.bin")

#Piper Constants
PIPER_DIR = os.path.join(BASE_DIR, "piper")
PIPER_PATH = os.path.join(PIPER_DIR, "piper.exe")
PIPER_MODEL_DIR = os.path.join(PIPER_DIR, "models")
PIPER_MODEL = os.path.join(PIPER_MODEL_DIR, "en_US-lessac-medium.onnx")

#Temp audio
TEMP_AUDIO = os.path.join(tempfile.gettempdir(), "tts_stt_input.wav")

#Download Models Functions
def download_whisper_model():
    if not os.path.exists(WHISPER_MODEL):
        os.makedirs(WHISPER_MODEL_DIR, exist_ok=True)
        url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin"
        print(f"Downloading whisper.cpp model...")
        urllib.request.urlretrieve(url, WHISPER_MODEL)
        print("Whisper model downloaded.")

def download_piper_model():
    if not os.path.exists(PIPER_MODEL):
        os.makedirs(PIPER_MODEL_DIR, exist_ok=True)
        url = "https://github.com/rhasspy/piper/releases/download/v0.3.2/en_US-lessac-medium.onnx"
        print(f"Downloading Piper model from {url} ...")
        urllib.request.urlretrieve(url, PIPER_MODEL)
        print("Piper model downloaded.")

#Record Audio Function
def record_audio(duration=5, fs=16000):
    print("Recording audio...")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    write(TEMP_AUDIO, fs, recording)
    return TEMP_AUDIO

#Transcribe Function
def transcribe_audio(audio_file):
    txt_file = audio_file + ".txt"
    subprocess.run([
        WHISPER_PATH,
        "-m", WHISPER_MODEL,
        "-f", audio_file,
        "-otxt"
    ], check=True)
    if os.path.exists(txt_file):
        with open(txt_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""

# ------------------- Text Processing -------------------
def get_3_longest_words(text):
    words = [w.strip(".,!?;:()[]{}\"'") for w in text.split()]
    words = [w for w in words if len(w) > 0]
    words_sorted = sorted(words, key=len, reverse=True)
    return words_sorted[:3]

#Text-to-Speech
def speak_with_piper(text):
    output_wav = tempfile.mktemp(suffix=".wav")
    subprocess.run([
        PIPER_PATH,
        "-m", PIPER_MODEL,
        "-f", output_wav
    ], input=text, text=True)
    subprocess.run(["powershell", "-c", f"(New-Object Media.SoundPlayer '{output_wav}').PlaySync();"])
    os.remove(output_wav)

#Main Loop
if __name__ == "__main__":
    # Step 1: Ensure models exist
    download_whisper_model()
    download_piper_model()

    full_text = ""
    print("Starting continuous speech recognition. Press Ctrl+C to stop.")

    try:
        while True:
            audio_file = record_audio(duration=5)
            phrase = transcribe_audio(audio_file)
            if phrase:
                print(f"\nYou said: {phrase}")
                full_text = " " + phrase
                longest_words = get_3_longest_words(full_text)
                print(f"3 longest words so far: {longest_words}")
                speak_with_piper(" ".join(longest_words))
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping...")