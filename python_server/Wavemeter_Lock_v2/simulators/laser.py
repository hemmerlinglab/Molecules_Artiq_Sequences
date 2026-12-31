
import numpy as np
import threading
import time


class LaserSimulator:

    def __init__(
        self,
        f0=200e12,
        sampling_rate=100,
        white_noise_std=1e6,
        random_walk_std=1e4,
        linear_drift=1e4,
        sin_drift_amplitude=5e6,
        sin_drift_frequency=0.01
    ):

        # Laser parameters
        self.f0 = f0
        self.sampling_rate = sampling_rate
        self.dt = 1.0 / sampling_rate

        # Noise parameters
        self.white_noise_std = white_noise_std
        self.random_walk_std = random_walk_std

        # Drift parameters
        self.linear_drift = linear_drift
        self.sin_drift_amplitude = sin_drift_amplitude
        self.sin_drift_frequency = sin_drift_frequency

        # Simulation state
        self.frequency = f0
        self.random_walk = 0.0
        self.start_time = None

        self.running = False
        self.thread = None
        
        self.offset_voltage = 0.0
        self.sensitivity_slope = 1e3

        self.lock = threading.Lock()

    def _simulate(self):

        self.start_time = time.monotonic()
        next_update = time.monotonic()

        while self.running:

            current_time = time.monotonic() - self.start_time

            # Linear drift
            linear = self.linear_drift * current_time

            # Sinusoidal drift
            sinusoidal = (
                self.sin_drift_amplitude *
                np.sin(
                    2 * np.pi *
                    self.sin_drift_frequency *
                    current_time
                )
            )

            # Random walk
            self.random_walk += np.random.normal(
                0,
                self.random_walk_std
            )

            # White frequency noise
            white_noise = np.random.normal(
                0,
                self.white_noise_std
            )

            # Total frequency
            new_frequency = (
                self.f0
                + linear
                + sinusoidal
                + self.random_walk
                + white_noise
            )

            with self.lock:
                self.frequency = new_frequency + self.sensitivity_slope * self.offset_voltage

            # Maintain sampling rate
            next_update += self.dt
            sleep_time = next_update - time.monotonic()

            if sleep_time > 0:
                time.sleep(sleep_time)
            else:
                next_update = time.monotonic()

    def start(self):

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._simulate,
            daemon=True
        )

        self.thread.start()

        print("Laser simulation started.")

    def stop(self):

        self.running = False

        if self.thread is not None:
            self.thread.join()

        print("Laser simulation stopped.")

    def set_voltage(self, voltage):
        self.offset_voltage = voltage
    
    def get_frequency(self):

        with self.lock:
            return self.frequency

    def get_frequency_deviation(self):

        with self.lock:
            return self.frequency - self.f0


# ==========================================
# EXAMPLE USAGE
# ==========================================

if __name__ == "__main__":

    laser = LaserSimulator(
        f0=200e12,
        sampling_rate=100,
        white_noise_std=1e6,
        random_walk_std=1e4,
        linear_drift=1e4,
        sin_drift_amplitude=5e6,
        sin_drift_frequency=0.01
    )

    laser.start()

    try:

        while True:

            frequency = laser.get_frequency()
            deviation = laser.get_frequency_deviation()

            print(
                f"Frequency: {frequency:.6f} Hz | "
                f"Deviation: {deviation / 1e6:.4f} MHz"
            )

            time.sleep(0.5)

    except KeyboardInterrupt:

        laser.stop()

