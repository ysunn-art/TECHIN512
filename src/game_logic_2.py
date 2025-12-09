# game_logic_2.py
# Precision shake game: control energy value within target range
# 10 levels with increasing difficulty, checks if in range when shaking stops

import time
import math

# Difficulty parameters (10 levels with progressive difficulty)
DIFFICULTY_SETTINGS = {
    "EASY": {
        "time_limit": 10.0,      # 10 seconds per level
        "base_energy": 100.0,    # Base energy target
        "total_levels": 2,       # Total levels (2 for quick testing)
        "energy_multiplier": 1.0, # Energy calculation multiplier
        "tolerance_ratio": 0.15,  # Tolerance range: ±15%
    },
    "MEDIUM": {
        "time_limit": 10.0,      # 10 seconds per level
        "base_energy": 100.0,    # Base energy target
        "total_levels": 10,      # Total levels
        "energy_multiplier": 1.0, # Energy calculation multiplier
        "tolerance_ratio": 0.10,  # Tolerance range: ±10%
    },
    "HARD": {
        "time_limit": 10.0,      # 10 seconds per level
        "base_energy": 100.0,    # Base energy target
        "total_levels": 10,      # Total levels
        "energy_multiplier": 1.0, # Energy calculation multiplier
        "tolerance_ratio": 0.07,  # Tolerance range: ±7%
    },
}


class ShakeGame:
    def __init__(self, difficulty, display, accel, neopixel, micro_switches):
        """
        Args:
            difficulty: "EASY" / "MEDIUM" / "HARD"
            display: Display instance
            accel: Accelerometer instance
            neopixel: Neo instance
            micro_switches: List of 4 buttons for final wire-cutting stage
        """
        self.difficulty = difficulty
        self.display = display
        self.accel = accel
        self.neopixel = neopixel
        self.switches = micro_switches
        self.settings = DIFFICULTY_SETTINGS.get(difficulty, DIFFICULTY_SETTINGS["EASY"])

        # Last acceleration reading (for calculating changes)
        self.last_accel = None

        # Current energy value
        self.energy = 0.0

        # Last time movement was detected
        self.last_movement_time = None

        # Stillness detection threshold (0.4s of no movement)
        self.stillness_threshold = 0.4

    def play(self):
        """
        Main game loop: 10 shake levels + 1 wire-cutting level
        Returns: True=bomb defused, False=failure
        """
        # Game start prompt
        self.display.display_text("Bomb Defusal!", "Shake to charge", "Then cut wires!", "")
        time.sleep(2.0)

        # Get total levels
        total_levels = self.settings["total_levels"]

        # Levels 1-10: Shake game
        for level in range(1, total_levels + 1):
            success = self._play_level(level)
            if not success:
                self._fail_defuse()
                return False

            # Level complete
            self._level_complete(level)

        # Level 11: Final wire-cutting stage
        self.display.display_text("Final Stage!", "Cut the wires", "in order!", "")
        time.sleep(2.0)

        success = self._defuse_stage()
        if not success:
            self._fail_defuse()
            return False

        # All levels complete
        self._win()
        return True

    def _play_level(self, level):
        """
        Single level logic (progressive difficulty increase)
        Returns: True=pass, False=fail
        """
        # Calculate required energy for this level (non-linear increase)
        # Using exponential formula: base_energy * (1.3 ^ (level - 1))
        base_energy = self.settings["base_energy"]
        target_energy = base_energy * (1.3 ** (level - 1))

        # Calculate tolerance range
        tolerance = target_energy * self.settings["tolerance_ratio"]
        min_energy = target_energy - tolerance
        max_energy = target_energy + tolerance

        # Reset energy
        self.energy = 0.0

        # Reset accelerometer
        self.accel.reset_ema()
        self.last_accel = None
        self.last_movement_time = None

        # Display level info
        self.display.display_text(
            "Level {}".format(level),
            "Target: {}".format(int(target_energy)),
            "Range: {}-{}".format(int(min_energy), int(max_energy)),
            "SHAKE!"
        )
        time.sleep(1.5)

        # Display initial state
        time_limit = self.settings["time_limit"]
        self._show_game_state(level, 0, target_energy, min_energy, max_energy, time_limit)
        time.sleep(0.3)

        # Start timer
        start_time = time.monotonic()
        self.last_movement_time = start_time

        # LED blink control
        last_blink = time.monotonic()
        led_on = False

        # Main game loop
        while True:
            current_time = time.monotonic()
            elapsed = current_time - start_time
            remaining = time_limit - elapsed

            # Timeout check
            if remaining <= 0:
                self.neopixel.off()
                return False

            # Blue LED blinks to indicate game in progress
            time_ratio = remaining / time_limit
            if time_ratio > 0.5:
                blink_interval = 0.6
            elif time_ratio > 0.2:
                blink_interval = 0.3
            else:
                blink_interval = 0.15

            if current_time - last_blink >= blink_interval:
                if led_on:
                    self.neopixel.off()
                    led_on = False
                else:
                    self.neopixel.blue()
                    led_on = True
                last_blink = current_time

            # Read acceleration
            x, y, z = self.accel.read_acceleration()

            # Calculate energy increment
            if self.last_accel is not None:
                # Calculate 3-axis acceleration changes
                dx = abs(x - self.last_accel[0])
                dy = abs(y - self.last_accel[1])
                dz = abs(z - self.last_accel[2])

                # Total change (Euclidean distance)
                delta = math.sqrt(dx*dx + dy*dy + dz*dz)

                # If significant movement detected (threshold 0.3)
                if delta > 0.3:
                    self.last_movement_time = current_time

                    # Apply difficulty multiplier
                    energy_gain = delta * self.settings["energy_multiplier"]

                    # Accumulate energy
                    self.energy += energy_gain

                    # Flash green LED for large shakes as feedback
                    if delta > 1.5:
                        self.neopixel.green()
                        led_on = False
                        last_blink = current_time

            # Update last acceleration
            self.last_accel = (x, y, z)

            # Check if still for threshold duration
            if self.last_movement_time is not None:
                stillness_duration = current_time - self.last_movement_time

                if stillness_duration >= self.stillness_threshold:
                    # Still for threshold duration, check if energy in range
                    if min_energy <= self.energy <= max_energy:
                        # Success! In range
                        self.neopixel.green()
                        time.sleep(0.5)
                        self.neopixel.off()
                        return True
                    else:
                        # Fail! Out of range, reset energy
                        self.neopixel.red()
                        time.sleep(0.3)
                        self.neopixel.off()

                        # Reset energy
                        self.energy = 0.0
                        self.last_movement_time = current_time

            # Update display (reduce refresh rate)
            if int(elapsed * 10) % 2 == 0:
                self._show_game_state(level, int(self.energy), int(target_energy),
                                     int(min_energy), int(max_energy), remaining)

            time.sleep(0.05)  # 50ms sampling rate

    def _show_game_state(self, level, current_energy, target_energy, min_energy, max_energy, remaining_time):
        """Display game state"""
        # Determine current energy status
        if current_energy < min_energy:
            status = "Too LOW!"
        elif current_energy > max_energy:
            status = "Too HIGH!"
        elif min_energy <= current_energy <= max_energy:
            status = "PERFECT!"
        else:
            status = "Keep going"

        # Generate simple progress indicator
        if target_energy > 0:
            ratio = min(1.5, current_energy / target_energy)
            bar_length = 12
            filled = int(ratio * bar_length)
            bar = "[" + "=" * min(filled, bar_length) + " " * max(0, bar_length - filled) + "]"
        else:
            bar = "[            ]"

        self.display.display_text(
            "Lv{} T:{}s".format(level, int(remaining_time)),
            "E:{} ({}~{})".format(current_energy, min_energy, max_energy),
            status,
            bar
        )

    def _level_complete(self, level):
        """Level complete"""
        self.display.display_text(
            "Level {} Clear!".format(level),
            "Perfect Stop!",
            "",
            "Next level..."
        )
        # Green LED celebration
        for _ in range(3):
            self.neopixel.green()
            time.sleep(0.15)
            self.neopixel.off()
            time.sleep(0.1)

    def _fail_shake(self, level):
        """Shake level failed"""
        self.display.display_text(
            "Level {} Failed".format(level),
            "Time's up!",
            "",
            "Game Over"
        )
        # Red LED effect
        self.neopixel.red()
        time.sleep(1.0)
        self.neopixel.off()

    def _fail_defuse(self):
        """Wire-cutting failed - bomb explodes"""
        self.display.display_text(
            "C4 activated",
            "",
            "BOOM!",
            ""
        )
        # Explosion effect
        self.neopixel.explosion_effect()

    def _win(self):
        """Game victory - bomb defused"""
        self.display.display_text(
            "BOMB DEFUSED!",
            "All 11 stages",
            "completed!",
            "You saved us!"
        )
        # Victory light effect
        for _ in range(5):
            self.neopixel.green()
            time.sleep(0.15)
            self.neopixel.blue()
            time.sleep(0.15)
        self.neopixel.off()

    # ======= Wire-cutting stage =======
    def _defuse_stage(self):
        """
        Final wire-cutting stage:
        1. Randomly generate order of 4 wires
        2. Display order for player to memorize
        3. Player presses buttons in order
        """
        import random

        num_wires = 4
        # Generate random permutation of [0,1,2,3] (manual shuffle implementation)
        expected_order = list(range(num_wires))

        # Fisher-Yates shuffle algorithm (CircuitPython compatible)
        for i in range(num_wires - 1, 0, -1):
            j = random.randrange(0, i + 1)
            expected_order[i], expected_order[j] = expected_order[j], expected_order[i]

        # Display order (convert index 0-3 to display 1-4)
        order_str = " ".join(str(i + 1) for i in expected_order)

        self.display.display_text(
            "Memorize order:",
            order_str,
            "",
            "You have 1s"
        )
        time.sleep(1.0)

        # Prompt to start input
        self.display.display_text(
            "Your turn!",
            "Cut wires",
            "in order",
            ""
        )

        # Player presses buttons in sequence
        for step, wire_idx in enumerate(expected_order, start=1):
            if not self._wait_for_switch(wire_idx, timeout=3.0):
                # Timeout or wrong button
                return False

            # Successfully cut one wire
            self.neopixel.green()
            time.sleep(0.3)
            self.neopixel.off()

            # Display progress
            self.display.display_text(
                "Wire {} cut!".format(step),
                "{}/4 done".format(step),
                "",
                ""
            )
            time.sleep(0.5)

        # All successful
        return True

    def _wait_for_switch(self, index, timeout):
        """
        Wait for specific button to be pressed, fails immediately if wrong button
        Args:
            index: Button index (0-3)
            timeout: Timeout in seconds
        Returns: True=correct, False=wrong or timeout
        """
        start = time.monotonic()

        while (time.monotonic() - start) < timeout:
            # Check all buttons
            for i, btn in enumerate(self.switches):
                btn.update()
                if btn.was_pressed():
                    if i == index:
                        # Correct button
                        return True
                    else:
                        # Wrong button! Immediate failure
                        return False
            time.sleep(0.01)

        # Timeout is also failure
        return False

