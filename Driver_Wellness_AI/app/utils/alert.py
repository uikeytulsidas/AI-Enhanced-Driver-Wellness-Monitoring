# # app/utils/alert.py
# import pygame
# import threading
# from pathlib import Path

# SOUND_PATH = Path(__file__).resolve().parent.parent / "assets" / "alert_sound.mp3"

# def play_alert_sound():
#     def _play():
#         try:
#             pygame.mixer.init()
#             pygame.mixer.music.load(str(SOUND_PATH))
#             pygame.mixer.music.play()
#         except Exception as e:
#             print("Alert sound error:", e)
#     threading.Thread(target=_play, daemon=True).start()

import platform
import winsound

def play_alert_sound():
    try:
        if platform.system() == "Windows":
            winsound.Beep(1200, 700)
        else:
            print("\a")  # Beep for Linux/macOS
    except Exception as e:
        print("Alert sound failed:", e)

