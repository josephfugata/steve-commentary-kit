"""What differs between a Mac and Windows, for the Python tools: import oskit before reading any file. The shell side is tools/env.sh."""
import glob, os, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; WIN = os.name == "nt"
if WIN and not sys.flags.utf8_mode:   # Windows would read Tagalog text in an old encoding: start again in UTF-8
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv], env=dict(os.environ, PYTHONUTF8="1")))
PY = Path(os.environ.get("KIT_PY", R/".venv"))/("Scripts/python.exe" if WIN else "bin/python")   # the Python with faster-whisper (tools/setup.sh makes it)
FONT = r"'C\:/Windows/Fonts/arial.ttf'" if WIN else "/System/Library/Fonts/Supplemental/Arial.ttf"   # as written inside an ffmpeg filter
NICE = [] if WIN else ["nice", "-n", "10"]; BASH = "bash"
if WIN:
    w = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet")   # programs winget just installed, before the Claude app has been opened again
    os.environ["PATH"] = os.pathsep.join([os.environ["PATH"], w + r"\Links", *glob.glob(w + r"\Packages\*"), *glob.glob(w + r"\Packages\*\*\bin"), r"C:\Program Files\nodejs"])
    git = shutil.which("git"); near = [str(p/"bin/bash.exe") for p in Path(git).resolve().parents] if git else []   # never Windows' own bash.exe: that one is Linux
    BASH = next((b for b in [*near, r"C:\Program Files\Git\bin\bash.exe", os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\bin\bash.exe")] if os.path.exists(b)), None) or sys.exit("Git for Windows is missing: https://git-scm.com/downloads/win")

def lock(path):
    """Hold the returned file for as long as the lock is needed. OSError: another window has it."""
    f = open(path, "w")
    if WIN: import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else: import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return f

def awake():
    """The computer stays awake until this program ends."""
    if WIN: import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    else: subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])

def speak(text, wav):
    """The computer's own voice, for drafts only."""
    if WIN:
        subprocess.run(["powershell", "-NoProfile", "-Command", "Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile($env:STEVE_WAV); $s.Speak($env:STEVE_TEXT); $s.Dispose()"],
                       env=dict(os.environ, STEVE_WAV=str(wav), STEVE_TEXT=text), check=True); return
    have = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout   # the Indonesian voice reads Tagalog vowels best
    subprocess.run(["say", *(["-v", "Damayanti"] if "Damayanti" in have else []), "--data-format=LEI16@22050", "-o", str(wav), text], check=True)
