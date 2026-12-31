
import time
import socket
import threading
import queue

from simple_pid import PID


# ============================================================
# USER CONFIGURATION
# ============================================================

SOCKET_HOST = "127.0.0.1"
SOCKET_PORT = 5005

CONTROL_INTERVAL = 0.1       # PID update interval (seconds)
SWITCH_SETTLING_TIME = 0.5   # Wait after switching WS-7 channel


# PID parameters (example values -- tune experimentally)
PID_CONFIG = {
    "CH1": {
        "Kp": 1.0,
        "Ki": 0.1,
        "Kd": 0.01,
        "setpoint": 780.000,
        "output_limits": (-5.0, 5.0),
    },
    "CH2": {
        "Kp": 1.0,
        "Ki": 0.1,
        "Kd": 0.01,
        "setpoint": 850.000,
        "output_limits": (-5.0, 5.0),
    },
}


# ============================================================
# HARDWARE INTERFACE
# Replace these functions with the WS-7 and laser APIs.
# ============================================================

def switch_wavemeter(channel):
    """
    Send command to WS-7 channel switcher.

    Implement using the actual WS-7 communication interface.
    """
    print(f"WS-7: switching to {channel}")
    # TODO: Send channel-switch command to hardware


def read_wavelength(channel):
    """
    Return wavelength in nm from the WS-7.

    Replace with the actual WS-7 measurement command.
    """
    # TODO: Read wavelength from WS-7
    raise NotImplementedError("Implement WS-7 wavelength readout")


def set_laser_output(channel, output):
    """
    Apply PID output to the corresponding laser actuator.

    output could represent piezo voltage, current, etc.
    """
    # TODO: Implement laser actuator communication
    print(f"{channel}: actuator output = {output:.4f}")


# ============================================================
# PID CONTROLLER MANAGER
# ============================================================

class LaserLockManager:

    def __init__(self, config):

        self.config = config
        self.pids = {}

        self.active_channel = None
        self.last_outputs = {}

        self.commands = queue.Queue()
        self.running = True

        # Create one independent PID per channel
        for channel, params in config.items():

            pid = PID(
                params["Kp"],
                params["Ki"],
                params["Kd"],
                setpoint=params["setpoint"],
                sample_time=CONTROL_INTERVAL,
                output_limits=params["output_limits"],
            )

            # All PIDs start disabled
            pid.set_auto_mode(False)

            self.pids[channel] = pid
            self.last_outputs[channel] = 0.0

        print("PID manager initialized.")

    # --------------------------------------------------------
    # Channel switching
    # --------------------------------------------------------

    def switch_channel(self, new_channel):

        if new_channel not in self.pids:
            print(f"Unknown channel: {new_channel}")
            return False

        if new_channel == self.active_channel:
            print(f"{new_channel} is already active.")
            return True

        print(f"Switching from {self.active_channel} to {new_channel}")

        # 1. Disable PID of the previous channel
        if self.active_channel is not None:

            old_pid = self.pids[self.active_channel]

            old_pid.set_auto_mode(False)

            print(f"PID {self.active_channel}: HOLD")

        # 2. Switch the WS-7 channel
        switch_wavemeter(new_channel)

        # 3. Allow the wavemeter measurement to settle
        time.sleep(SWITCH_SETTLING_TIME)

        # 4. Change active channel
        self.active_channel = new_channel

        # 5. Activate the new channel PID
        new_pid = self.pids[new_channel]

        new_pid.set_auto_mode(
            True,
            last_output=self.last_outputs[new_channel]
        )

        print(f"PID {new_channel}: ACTIVE")

        return True

    # --------------------------------------------------------
    # PID control loop
    # --------------------------------------------------------

    def control_step(self):

        if self.active_channel is None:
            return

        channel = self.active_channel
        pid = self.pids[channel]

        # Read WS-7 wavelength
        wavelength = read_wavelength(channel)

        # Calculate PID output
        output = pid(wavelength)

        # Store output for later reactivation
        self.last_outputs[channel] = output

        # Apply output to corresponding laser
        set_laser_output(channel, output)

        print(
            f"{channel} | "
            f"Wavelength: {wavelength:.6f} nm | "
            f"Setpoint: {pid.setpoint:.6f} nm | "
            f"Output: {output:.4f}"
        )

    # --------------------------------------------------------
    # Command processing
    # --------------------------------------------------------

    def process_commands(self):

        while True:

            try:
                command = self.commands.get_nowait()

            except queue.Empty:
                break

            command = command.strip().upper()

            if command.startswith("SWITCH "):

                channel = command.split()[1]
                self.switch_channel(channel)

            elif command == "HOLD":

                if self.active_channel is not None:

                    self.pids[
                        self.active_channel
                    ].set_auto_mode(False)

                    print("Current PID on HOLD")

            elif command.startswith("SETPOINT "):

                parts = command.split()

                if len(parts) == 3:

                    channel = parts[1]
                    value = float(parts[2])

                    if channel in self.pids:
                        self.pids[channel].setpoint = value
                        print(
                            f"{channel} setpoint = {value}"
                        )

            elif command == "STATUS":

                print(f"Active channel: {self.active_channel}")

                for channel, pid in self.pids.items():
                    print(
                        channel,
                        "ACTIVE" if pid.auto_mode else "HOLD",
                        "Setpoint:", pid.setpoint
                    )

            elif command == "QUIT":

                self.running = False

    # --------------------------------------------------------
    # Main loop
    # --------------------------------------------------------

    def run(self):

        print("Starting laser locking system.")

        # Start with CH1
        self.switch_channel(list(self.pids.keys())[0])

        while self.running:

            self.process_commands()

            if not self.running:
                break

            if self.active_channel is not None:

                pid = self.pids[self.active_channel]

                if pid.auto_mode:

                    try:
                        self.control_step()

                    except Exception as error:
                        print("Control error:", error)
                        pid.set_auto_mode(False)
                        print("PID disabled for safety.")

            time.sleep(CONTROL_INTERVAL)

        # Disable all controllers on shutdown
        for pid in self.pids.values():
            pid.set_auto_mode(False)

        print("Laser locking system stopped.")


# ============================================================
# TCP SOCKET SERVER
# ============================================================

def socket_server(manager):

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((SOCKET_HOST, SOCKET_PORT))
    server.listen(5)

    print(
        f"Socket server listening on "
        f"{SOCKET_HOST}:{SOCKET_PORT}"
    )

    while manager.running:

        try:

            server.settimeout(1.0)
            conn, addr = server.accept()

            with conn:

                command = conn.recv(1024).decode().strip()

                print(f"Socket command from {addr}: {command}")

                manager.commands.put(command)

                conn.sendall(b"Command received\n")

        except socket.timeout:
            continue

        except OSError:
            break

    server.close()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    manager = LaserLockManager(PID_CONFIG)

    socket_thread = threading.Thread(
        target=socket_server,
        args=(manager,),
        daemon=True
    )

    socket_thread.start()

    try:
        manager.run()

    except KeyboardInterrupt:
        print("Keyboard interrupt.")

    finally:
        manager.running = False

