import board
import neopixel
import time


class Neo:
    def __init__(self):
        self.pixels = neopixel.NeoPixel(board.D6, 1, brightness=0.3, auto_write=True)

    def set_color(self, r: int, g: int, b: int):
        self.pixels[0] = (r, g, b)

    def off(self):
        self.pixels.fill((0, 0, 0))

    def red(self):
        self.pixels.fill((255, 0, 0))

    def green(self):
        self.pixels.fill((0, 255, 0))

    def blue(self):
        self.pixels.fill((0, 0, 255))

    def police_flash(self, duration: float = 0.2):
        for _ in range(4):
            self.red()
            time.sleep(duration)
            self.blue()
            time.sleep(duration)
        self.off()

    def success_effect(self):
        # Simple: flash green a few times (can be made more complex later)
        self.set_color(0, 50, 0)

    def error_effect(self):
        self.set_color(50, 0, 0)

    def set_countdown(self, ratio: float):
        """
        Change color based on remaining time ratio:
        Green -> Yellow -> Red
        """
        ratio = max(0.0, min(1.0, ratio))
        # 1 -> 0: G decreases, R increases
        r = int(50 * (1 - ratio))
        g = int(50 * ratio)
        self.set_color(r, g, 0)

    def explosion_effect(self):
        """
        Simulate bomb explosion effect:
        1. Red LED blinks, increasingly rapid (countdown feel)
        2. Finally white light blinks to represent explosion
        Total duration: ~4 seconds
        """
        # Stage 1: Slow blink (2 times, 0.3s interval)
        for _ in range(2):
            self.red()
            time.sleep(0.3)
            self.off()
            time.sleep(0.3)

        # Stage 2: Medium speed blink (3 times, 0.2s interval)
        for _ in range(3):
            self.red()
            time.sleep(0.2)
            self.off()
            time.sleep(0.2)

        # Stage 3: Fast blink (4 times, 0.1s interval)
        for _ in range(4):
            self.red()
            time.sleep(0.1)
            self.off()
            time.sleep(0.1)

        # Stage 4: Ultra-fast blink (6 times, 0.05s interval)
        for _ in range(6):
            self.red()
            time.sleep(0.05)
            self.off()
            time.sleep(0.05)

        # Explosion! Intense white light flashes 3 times
        for _ in range(3):
            self.set_color(255, 255, 255)  # Full brightness white
            time.sleep(0.12)
            self.off()
            time.sleep(0.08)

        # Finally keep dark red (embers)
        self.set_color(30, 0, 0)
        time.sleep(0.3)
        self.off()
