import time
import pyautogui

from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import POINTER, cast


# -----------------------------
# AUDIO SETUP
# -----------------------------

devices = AudioUtilities.GetSpeakers()

# This is the correct way for AudioDevice objects
interface = devices.EndpointVolume

volume = cast(interface, POINTER(IAudioEndpointVolume))

print("Channels:", volume.GetChannelCount())
# -----------------------------
# CONFIGURATION
# -----------------------------
UPDATE_RATE = 0.01      # seconds (10ms = 100Hz)
SMOOTHING = 0.15        # 0 → no smoothing, 1 → very slow
DEAD_ZONE = 0.03        # center dead zone
MIN_VOLUME = 0.0        # optional floor (0.0 = mute allowed)

# -----------------------------
# SCREEN SETUP
# -----------------------------
screen_width, _ = pyautogui.size()

# -----------------------------
# STATE
# -----------------------------
smooth_balance = 0.0

print("Mouse Audio Panner running... Press Ctrl+C to stop.")

first = True

try:
    while True:
        # Get mouse position
        x, _ = pyautogui.position()

        # Normalize to -1 → +1
        balance = (x / screen_width) * 2 - 1

        # Dead zone (center stability)
        if abs(balance) < DEAD_ZONE:
            balance = 0.0

        # Exponential smoothing
        smooth_balance = (SMOOTHING * smooth_balance +
                          (1 - SMOOTHING) * balance)

        # Equal-power panning (much better than linear)
        import math

        # Get current master volume (0.0 → 1.0)
        if first == True:
            master_vol = volume.GetMasterVolumeLevelScalar()
            first = False

        # Equal-power panning ONLY (no master volume interaction)
        angle = (smooth_balance + 1) * (math.pi / 4)

        left = math.cos(angle)*master_vol
        right = math.sin(angle)*master_vol

        # Apply volumes
        volume.SetChannelVolumeLevelScalar(0, left, None)
        volume.SetChannelVolumeLevelScalar(1, right, None)

        # Debug (optional)
        # print(f"x={x} bal={smooth_balance:.2f} L={left:.2f} R={right:.2f}")

        time.sleep(UPDATE_RATE)

except KeyboardInterrupt:
    print("\nStopped.")