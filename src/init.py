from display import Display
from button import Button
from rotary_encoder import RotaryEncoder
import time


DIFFICULTIES = ["EASY", "MEDIUM", "HARD"]


def show_splash_animation(display, neopixel):
    """
    Display splash screen animation with countdown timer.
    Shows bomb timer going from 00:00 -> 01:00 -> 00:59 with LED feedback.
    """
    # Splash screen animation
    display.startup_animation(neopixel)
    display.display_text(
        "  .-----.  ",
        "  | C4  |  ",
        "  |00:00|  ",
        "  '-----'  "
    )

    time.sleep(1)
    neopixel.blue()
    display.display_text(
        "  .-----.  ",
        "  | C4  |  ",
        "  |01:00|  ",
        "  '-----'  "
    )
    time.sleep(1)
    neopixel.off()
    display.display_text(
        "  .-----.  ",
        "  | C4  |  ",
        "  |00:59|  ",
        "  '-----'  "
    )
    time.sleep(1)
    display.display_text("", "", "", "")
    time.sleep(0.3)


def show_tutorial(display, encoder_button):
    """
    Display interactive tutorial pages.
    User presses rotary encoder button to advance through each page.
    """
    pages = [
        # Page 1: Game introduction
        [
            "Bomb Defusal!",
            "Charge energy",
            "Then cut wires",
            "[Press antenna]"
        ],

        # Page 2: Stage 1 instructions
        [
            "Stage 1-10:",
            "Shake to gain",
            "STOP in range!",
            "[Press antenna]"
        ],

        # Page 3: Key rules
        [
            "Stop 0.3s to",
            "check range.",
            "Out of range?",
            "energy lost!"
        ],

        # Page 4: Stage 2 instructions
        [
            "Stage 11:",
            "Memorize wire",
            "order, then",
            "press the switches"
        ],

        # Page 5: LED hints
        [
            "Blue = Playing",
            "Green = Success",
            "Red = Boom!",
            "[Press antenna]"
        ],

        # Page 6: Start game
        [
            "11 stages total",
            "Defuse the",
            "bomb!",
            "[Press to START]"
        ]
    ]

    current_page = 0

    while current_page < len(pages):
        page = pages[current_page]

        # Display current page
        display.display_text(page[0], page[1], page[2], page[3])

        # Wait for rotary encoder button press
        while True:
            encoder_button.update()
            if encoder_button.was_pressed():
                # Wait for button release to avoid continuous trigger
                while encoder_button.is_pressed():
                    encoder_button.update()
                    time.sleep(0.01)
                break
            time.sleep(0.01)

        # Turn to next page
        current_page += 1

    # Tutorial complete, clear display
    display.display_text("", "", "", "")


def select_difficulty(dp: Display, encoder: RotaryEncoder, btn: Button) -> str:
    """
    Rotate encoder to select difficulty, press encoder button to confirm.
    Returns selected difficulty string, e.g. "EASY".
    """
    idx = 0
    last_pressed = False

    # Initial display
    dp.display_text("Select Level", DIFFICULTIES[idx], "", "")

    while True:
        # 1. Update encoder state
        encoder.update()
        delta = encoder.get_delta()

        # 2. If rotated, update current index and refresh screen
        if delta != 0:
            idx = (idx + delta) % len(DIFFICULTIES)  # Allow rotation both ways
            dp.display_text("Select Level", DIFFICULTIES[idx], "", "")

        # 3. Detect press: only trigger at moment of "not pressed → pressed" (debounce + edge trigger)
        btn.update()
        pressed = btn.is_pressed()
        if pressed and not last_pressed:
            # Confirm selection
            dp.display_text("Level Confirm", DIFFICULTIES[idx], "", "")
            time.sleep(0.5)  # Give some feedback time
            return DIFFICULTIES[idx]

        last_pressed = pressed
        time.sleep(0.01)  # Small delay to reduce jitter & CPU usage
