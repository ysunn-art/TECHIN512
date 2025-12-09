import board
import displayio
import terminalio
import time
import i2cdisplaybus

from adafruit_display_text import label
import adafruit_displayio_ssd1306
import neo


class Display:
    # Constructor
    def __init__(self):
        self.i2c = board.I2C()
        displayio.release_displays()
        self.display_bus = i2cdisplaybus.I2CDisplayBus(self.i2c, device_address=0x3C)
        self.display = adafruit_displayio_ssd1306.SSD1306(
            self.display_bus, width=128, height=64
        )
        self.splash = displayio.Group()
        self.display.root_group = self.splash

    def display_text(self, line1: str, line2: str, line3: str, line4: str):
        """Internal utility: display four lines of text"""
        main_group = displayio.Group()
        lines = [line1, line2, line3, line4]
        y_positions = [12, 28, 44, 58]

        for i, txt in enumerate(lines):
            s = ("" if txt is None else str(txt)).strip()
            if not s:
                continue
            lbl = label.Label(
                terminalio.FONT,
                text=s,
                color=0xFFFFFF,
                anchor_point=(0.5, 0.5),
                anchored_position=(64, y_positions[i])
            )
            main_group.append(lbl)

        self.display.root_group = main_group
        

        

    

    def startup_animation(self, neolight: neo.Neo):
        """
        Dynamically display "Bomb has been planted"
        Show one word per frame with rapid green neon lights
        Total duration ~2 seconds
        """
        words = ["Bomb", "has", "been", "planted"]

        # Display each word
        for word in words:
            # Turn on green light
            neolight.green()

            # Display current word
            main_group = displayio.Group()
            word_label = label.Label(
                terminalio.FONT,
                text=word,
                color=0xFFFFFF,
                scale=2,  # Enlarge text
                anchor_point=(0.5, 0.5),
                anchored_position=(64, 32)  # Screen center
            )
            main_group.append(word_label)
            self.display.root_group = main_group

            # Hold for 0.25s (green light on)
            time.sleep(0.25)

            # Turn off green light (creates blinking effect)
            neolight.off()

            # Brief blackout for 0.25s
            time.sleep(0.25)

        # Finally turn off light and clear display
        neolight.off()
        self.display.root_group = displayio.Group()
   
 
