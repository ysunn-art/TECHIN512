import time
import board
from display import Display
import neo
from rotary_encoder import RotaryEncoder
import button
import init
import accelerometer
import game_logic_2


# Initialize all components
display = Display()
neopixel = neo.Neo()
re_btn = button.Button(board.D7)
encoder = RotaryEncoder(pin_a=board.D9, pin_b=board.D8)
acceler = accelerometer.Accelerometer()
m_switch1 = button.Button(board.D0)
m_switch2 = button.Button(board.D1)
m_switch3 = button.Button(board.D2)
m_switch4 = button.Button(board.D3)
switchs = [m_switch1, m_switch2, m_switch3, m_switch4]

# Splash screen animation
init.show_splash_animation(display, neopixel)

# Display interactive tutorial (use rotary encoder button to flip pages)
init.show_tutorial(display, re_btn)
time.sleep(0.5)

while True:
    # Select difficulty
    difficulty = init.select_difficulty(display, encoder, re_btn)
    display.display_text("Level Selected", difficulty, "", "")
    time.sleep(1.0)

    # Bomb defusal game (shake + wire cutting)
    game = game_logic_2.ShakeGame(difficulty, display, acceler, neopixel, switchs)
    result = game.play()

    # Display result screen after game ends
    if result:
        display.display_text("You win!", "Play again?", "", "Press to confirm")
    else:
        display.display_text("Game Over", "Play again?", "", "Press to confirm")

    # Wait on this screen until user "clicks" button
    while True:
        re_btn.update()  # Must call every loop
        if re_btn.was_pressed():  # Only triggers once on not pressed -> pressed
            break
        time.sleep(0.01)

    # Wait a bit more for player to release button, avoid entering next screen while still pressed
    while True:
        re_btn.update()
        if not re_btn.is_pressed():
            break
        time.sleep(0.01)

    # Will loop back to while True top, enter next round of difficulty selection
