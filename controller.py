import pygame
import time
from dataclasses import dataclass
from typing import List, Dict

from config import (
    STICK_DEADZONE,
    AXIS_THRESHOLD,
    POLL_INTERVAL,
)

# =============================
# Button Mapping
# =============================

BUTTON_MAP = {
    0: "CROSS",
    1: "CIRCLE",
    2: "SQUARE",
    3: "TRIANGLE",
    4: "SHARE",
    5: "PS",
    6: "OPTIONS",
    7: "L3",
    8: "R3",
    9: "L1",
    10: "R1",
    11: "DPAD_UP",
    12: "DPAD_DOWN",
    13: "DPAD_LEFT",
    14: "DPAD_RIGHT",
}

# =============================

@dataclass
class ControllerEvent:
    type: str
    control: str
    value: int | None


class DualSenseController:

    def __init__(self):
        pygame.init()
        pygame.joystick.init()

        if pygame.joystick.get_count() == 0:
            raise RuntimeError("No controller detected.")

        self.joystick = pygame.joystick.Joystick(0)
        self.joystick.init()

        self.prev_buttons: Dict[int, int] = {}
        self.prev_axes: Dict[str, int] = {}

        self._init_state()

    # -------------------------

    def _init_state(self):
        for i in range(self.joystick.get_numbuttons()):
            self.prev_buttons[i] = self.joystick.get_button(i)

        axes_map = self._read_axes_raw()
        for name, value in axes_map.items():
            self.prev_axes[name] = value

    # -------------------------

    def _apply_deadzone(self, v: float) -> float:
        if abs(v) < STICK_DEADZONE:
            return 0.0
        sign = 1 if v > 0 else -1
        return sign * ((abs(v) - STICK_DEADZONE) / (1 - STICK_DEADZONE))

    # -------------------------

    def _normalize_stick(self, raw: float) -> int:
        raw = self._apply_deadzone(raw)
        midi = int((raw + 1.0) * 63.5)
        return max(0, min(127, midi))

    def _normalize_trigger(self, raw: float) -> int:
        midi = int(raw * 127)
        return max(0, min(127, midi))

    # -------------------------

    def _read_axes_raw(self) -> Dict[str, int]:
        axes = {}

        axes["LEFT_STICK_X"]  = self._normalize_stick(self.joystick.get_axis(0))
        axes["LEFT_STICK_Y"]  = self._normalize_stick(-self.joystick.get_axis(1))
        axes["RIGHT_STICK_X"] = self._normalize_stick(self.joystick.get_axis(2))
        axes["RIGHT_STICK_Y"] = self._normalize_stick(-self.joystick.get_axis(3))

        axes["L2"] = self._normalize_trigger((self.joystick.get_axis(4) + 1) / 2)
        axes["R2"] = self._normalize_trigger((self.joystick.get_axis(5) + 1) / 2)

        return axes

    # -------------------------

    def poll(self) -> List[ControllerEvent]:
        pygame.event.pump()
        events: List[ControllerEvent] = []

        # Buttons
        for i in range(self.joystick.get_numbuttons()):
            current = self.joystick.get_button(i)
            previous = self.prev_buttons[i]

            if current != previous:
                control_name = BUTTON_MAP.get(i, f"BUTTON_{i}")

                if current:
                    events.append(ControllerEvent("BUTTON_DOWN", control_name, None))
                else:
                    events.append(ControllerEvent("BUTTON_UP", control_name, None))

                self.prev_buttons[i] = current

        # Axes
        current_axes = self._read_axes_raw()

        for name, current_value in current_axes.items():
            previous_value = self.prev_axes.get(name, 0)

            if abs(current_value - previous_value) >= AXIS_THRESHOLD:
                events.append(
                    ControllerEvent("AXIS_CHANGE", name, current_value)
                )
                self.prev_axes[name] = current_value

        return events


# Standalone Test
if __name__ == "__main__":
    controller = DualSenseController()
    print("Controller running...")

    try:
        while True:
            evs = controller.poll()
            for e in evs:
                print(e)
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        pygame.quit()
