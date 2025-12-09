# button.py
import digitalio
from adafruit_debouncer import Debouncer


class Button:
    def __init__(self, pin):
        # Configure pin
        io = digitalio.DigitalInOut(pin)
        io.direction = digitalio.Direction.INPUT
        io.pull = digitalio.Pull.UP  # Common wiring: pressed=LOW

        # Pass to Debouncer
        self._deb = Debouncer(io)  # Default ~10ms debounce

    def update(self):
        """Must be called repeatedly in main loop"""
        self._deb.update()

    def is_pressed(self) -> bool:
        """
        Current stable state: True = pressed (also True for long press)
        Debouncer.value corresponds to "level", high=not pressed, low=pressed
        So we invert it here
        """
        return not self._deb.value

    def was_pressed(self) -> bool:
        """
        Whether this frame just transitioned from "not pressed" to "pressed" (edge trigger)
        Used to confirm a click (e.g., selecting difficulty, confirming wire cut)
        """
        return self._deb.fell
