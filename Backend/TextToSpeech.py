import random
import asyncio
import edge_tts
import os
import subprocess
import time
from dotenv import dotenv_values

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

env_vars= dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice", "en-US-GuyNeural")

async def TextToAudioFile(text) -> None:
    file_path=r"Data\speech.mp3"

    if os.path.exists(file_path):
        os.remove(file_path)

    communicate = edge_tts.Communicate(text, AssistantVoice,pitch="+5Hz",rate="+13%")
    await communicate.save(r"Data\speech.mp3")

def IsAudioReady(file_path):
    return os.path.exists(file_path) and os.path.getsize(file_path) > 0

def PlayWithPygame(file_path, func):
    pygame.mixer.init()
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        if func() == False:
            pygame.mixer.music.stop()
            break
        pygame.time.Clock().tick(10)

    pygame.mixer.quit()
    return True

def PlayWithWindowsMedia(file_path):
    absolute_path = os.path.abspath(file_path)
    command = (
        "Add-Type -AssemblyName PresentationCore; "
        f"$player = New-Object System.Windows.Media.MediaPlayer; "
        f"$player.Open([uri]'{absolute_path}'); "
        "$player.Play(); "
        "while ($player.NaturalDuration.HasTimeSpan -eq $false) { Start-Sleep -Milliseconds 50 }; "
        "$duration = $player.NaturalDuration.TimeSpan.TotalMilliseconds; "
        "Start-Sleep -Milliseconds ([int]$duration + 250); "
        "$player.Close();"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return True

def TTS(Text, func=lambda r=None: True):
    file_path = r"Data\speech.mp3"

    for attempt in range(2):
        try:
            asyncio.run(TextToAudioFile(Text))

            if not IsAudioReady(file_path):
                raise RuntimeError("TTS audio file was not created.")

            try:
                return PlayWithPygame(file_path, func)
            except Exception as playback_error:
                print(f"Pygame playback failed: {playback_error}")
                return PlayWithWindowsMedia(file_path)

        except Exception as e:
            print(f"Error in TTS attempt {attempt + 1}: {e}")
            time.sleep(0.5)

    return False


def TextToSpeech(Text, func=lambda r=None: True):
    Data=str(Text).split(".")

    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

    if len(Data)>4 and len(Text)>=250:
        summary = ".".join(Text.split(".")[0:2]).strip()
        return TTS(f"{summary}. {random.choice(responses)}", func)
            
    else:
        return TTS(Text, func)

if __name__=="__main__":
    while True:
        TextToSpeech(input("Enter the text:"))
