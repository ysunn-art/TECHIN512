
import board
import busio
import digitalio
import displayio
import terminalio
import neopixel
import time
import math
from rotary_encoder import RotaryEncoder
import i2cdisplaybus

from adafruit_display_text import label
import adafruit_displayio_ssd1306
import adafruit_adxl34x
# If using wav playback:
import audiocore
import audiobusio
# import audiopwmio

#I create this class  at the begingning because i wish to play sounds to increase the experience of the ganme, but our 
#esp c3 has limited pins and i was not able to connect the speaker(it needs 3 pins).




class Speaker:
    def __init__(self):
        # Configure based on whether using PWM or I2S
        pass

    def play_wav(self, filename: str):
        """Play specified wav file (non-blocking/blocking implementation as needed)"""
        # with open(filename, "rb") as f:
        #     wav = audiocore.WaveFile(f)
        #     self.audio.play(wav)
        pass

    def stop(self):
        """Stop playback"""
        # if self.audio.playing:
        #     self.audio.stop()
        pass
