import time
import board
import adafruit_adxl34x


class Accelerometer:
    def __init__(self, alpha=0.2, threshold=5.0, hysteresis=2.0):
        i2c = board.I2C()
        self.accelerometer = adafruit_adxl34x.ADXL345(i2c)

        self.alpha = alpha
        self.threshold = threshold
        self.hysteresis = hysteresis

        # Zero-point calibration: take average over time at boot as stationary baseline
        self.zero_x, self.zero_y, self.zero_z = self._calibrate_zero(samples=50, delay=0.01)

        # EMA state (smoothed values)
        self.sx = 0.0
        self.sy = 0.0
        self.sz = 0.0

        # Last returned direction, for hysteresis
        self._last_dir = None

    def _calibrate_zero(self, samples=50, delay=0.01):
        """Sample multiple times at rest and take average as zero-point/gravity baseline."""
        sum_x = sum_y = sum_z = 0.0
        for _ in range(samples):
            x, y, z = self.accelerometer.acceleration
            sum_x += x
            sum_y += y
            sum_z += z
            time.sleep(delay)
        return (sum_x / samples, sum_y / samples, sum_z / samples)

    def read_raw(self):
        """Return raw acceleration after zero-point removal (x, y, z)."""
        x, y, z = self.accelerometer.acceleration
        return (x - self.zero_x, y - self.zero_y, z - self.zero_z)

    def read_acceleration(self):
        """Return raw acceleration after zero-point removal (x, y, z), equivalent to read_raw()."""
        return self.read_raw()

    def _update_ema(self):
        """Update EMA smoothed values, called on each read_tilt()."""
        x, y, z = self.read_raw()
        a = self.alpha

        self.sx = a * x + (1.0 - a) * self.sx
        self.sy = a * y + (1.0 - a) * self.sy
        self.sz = a * z + (1.0 - a) * self.sz

    def reset_ema(self):
        """Reset EMA state to eliminate accumulated drift"""
        self.sx = 0.0
        self.sy = 0.0
        self.sz = 0.0

    def is_neutral(self, neutral_threshold=2.5):
        """Check if device is in neutral/flat position

        Args:
            neutral_threshold: Maximum tilt angle (m/s²), default 2.5 is half of tilt threshold

        Returns:
            True if both x and y axis accelerations are below threshold
        """
        self._update_ema()
        abs_x = abs(self.sx)
        abs_y = abs(self.sy)
        return abs_x < neutral_threshold and abs_y < neutral_threshold

    def read_tilt(self):
        """
        Determine primary tilt direction based on EMA-smoothed acceleration.
        Returns "LEFT" / "RIGHT" / "UP" / "DOWN" / None
        Convention:
        - y axis: left/right
        - x axis: forward/backward (adjust based on your actual board orientation)
        No direction memory/hysteresis here, leave that to game logic.
        """
        self._update_ema()
        x, y = self.sx, self.sy

        t = self.threshold

        abs_x = abs(x)
        abs_y = abs(y)

        # No significant tilt, return no direction
        if abs_x < t and abs_y < t:
            return None

        # Whichever absolute value is larger becomes the primary direction
        if abs_y >= abs_x:
            return "RIGHT" if y > 0 else "LEFT"
        else:
            return "DOWN" if x > 0 else "UP"  # Reversed UP and DOWN
