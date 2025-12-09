# ESP32-C3 Bomb Defusal Game

A two-stage physical game on ESP32-C3: shake to charge energy, then cut wires in the right order. Runs with an SSD1306 OLED, ADXL345 accelerometer, a rotary encoder with button, four micro switches, and a single NeoPixel.

## Hardware
- MCU: ESP32-C3 (CircuitPython build).
- Display: 128x64 SSD1306 over I2C (addr 0x3C).
- Motion: ADXL345 over I2C.
- Input:
  - Rotary encoder on D9/D8 with push button on D7.
  - Four micro switches on D0–D3 (wire-cut stage).
- LED: 1× NeoPixel on D6.
- Power: 5V/USB with level-safe wiring for peripherals.
- Audio (planned): speaker or buzzer; `sound_resources/` contains WAVs to hook up later.

### Pin Reference
- I2C: SDA/SCL from `board.I2C()` (default ESP32-C3 pins).
- NeoPixel: D6.
- Encoder: A=D9, B=D8; encoder button: D7.
- Micro switches: D0, D1, D2, D3.

## Gameplay
1) **Tutorial & Difficulty**
   - On boot you see a “Bomb has been planted” splash.
   - Press the encoder button to flip through tutorial pages.
   - Rotate to choose difficulty (`EASY`, `MEDIUM`, `HARD`), press to confirm.

2) **Shake-to-Charge Stages**
   - There are 10 levels (EASY uses 2 for quicker demo).
   - Each level sets a target energy and tolerance band.
   - Shake to accumulate energy (based on accel deltas). When you stop moving for ~0.4s, the game checks if you’re inside the band:
     - In range → level clear (green flash).
     - Too low/high → energy resets; try again within the time limit.
   - NeoPixel blinks blue while active; flashes green on good shakes.

3) **Wire-Cutting Final Stage**
   - A random order for 4 wires is shown for 1 second.
   - Press the corresponding switches (D0–D3) in order; 3s timeout each step.
   - Wrong switch or timeout → explosion; all correct → bomb defused.

4) **End Screen**
   - Shows Win/Lose and waits for an encoder button press to restart.

## Controls & Feedback
- Rotate encoder: navigate difficulty.
- Encoder button: confirm selections, advance tutorial, restart after a round.
- Micro switches: represent wires 1–4.
- NeoPixel: blue = in-game, green = success feedback, red/white = explosion effect.
- OLED: shows prompts, timers, target ranges, and status bars.

## Code Map
- `src/code.py` – main loop: startup animation, tutorial, difficulty select, game loop.
- `src/game_logic_2.py` – shake levels + wire-cut stage, difficulty settings.
- `src/accelerometer.py` – ADXL345 zero-calibration, EMA smoothing, tilt detection.
- `src/display.py` – OLED text display and startup animation.
- `src/neo.py` – NeoPixel color/effects.
- `src/button.py`, `src/rotary_encoder.py` – debounced inputs.
- `src/init.py` – hardware initialization and setup.
- `src/speaker.py` – audio output control (for future sound integration).
- `sound_resources/` – WAV assets (not yet wired to speaker).

## Build/Run (CircuitPython)
1. Flash ESP32-C3 with a CircuitPython build that supports your board.
2. Copy `src/` files, `sound_resources/`, and this `readme.md` to the CIRCUITPY drive.
3. Ensure libraries are in `/lib`: `adafruit_display_text`, `adafruit_display_shapes`, `adafruit_displayio_ssd1306`, `adafruit_adxl34x`, `adafruit_debouncer`, `neopixel`, `i2cdisplaybus` (and audio libs if you add sound).
4. Reset the board; the game starts automatically from `code.py`.

## Future Improvements
- Wire up audio playback via `speaker.py` using the provided WAVs.
- Add scorekeeping/highest level reached.
- Tune energy thresholds and timing per difficulty on real hardware.
