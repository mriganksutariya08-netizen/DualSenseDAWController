# mapping.py

import math

# =============================

from config import (
    # Layer outputs (fully declarative)
    BASE_OUTPUTS,
    MOD_OUTPUTS,
    LEFT_RADIAL_OUTPUTS,
    RIGHT_RADIAL_OUTPUTS,

    # Axis + stick config
    CC_LEFT_STICK_X,
    CC_LEFT_STICK_Y,
    CC_R2,
    CC_L2,
    LEFT_STICK_MODE,
    RIGHT_STICK_MODE,
    RADIAL_REQUIRE_CENTER,
    AXIS_THRESHOLD,
    CC_ACTION,
)

# =============================

# Central CC action definitions for digital button mappings.
# Use in layer outputs as: ("CC_ACTION", "ACTION_NAME")
CC_ACTION_MAP = {
    # "MUTE": {"cc": 20, "on": 127, "off": 0},
    # "SOLO": {"cc": 21, "on": 127, "off": 0},
}

class MappingEngine:

    def __init__(self, state_manager):

        self.state = state_manager

        # ---------------------------------
        # Stick State Memory
        # ---------------------------------

        # Current live values
        self.stick_values = {
            "LEFT": {"X": 64, "Y": 64},
            "RIGHT": {"X": 64, "Y": 64},
        }

        # Radial sector memory (stores output tuple, not logical name)
        self.stick_sector_state = {
            "LEFT": None,
            "RIGHT": None,
        }

        # 2CC latching memory
        self.stick_last_value = {
            "LEFT_X": 64,
            "LEFT_Y": 64,
            "RIGHT_X": 64,
            "RIGHT_Y": 64,
        }

        # Trigger memory
        self.trigger_last_value = {
            "L2": 0,
            "R2": 0,
        }

        # ---------------------------------
        # Layer Outputs (Declarative)
        # ---------------------------------

        self.layer_outputs = {
            "BASE": BASE_OUTPUTS,
            "MOD": MOD_OUTPUTS,
        }

    # ==========================================================
    # AXIS HANDLING
    # ==========================================================

    def _handle_axis(self, control, value):

        # Triggers
        if control in ("L2", "R2"):
            return self._handle_trigger(control, value)

        # Sticks
        if control.startswith("LEFT_STICK"):
            return self._handle_stick("LEFT", control, value)

        if control.startswith("RIGHT_STICK"):
            return self._handle_stick("RIGHT", control, value)

        return None

    # ==========================================================
    # Trigger (Continuous)
    # ==========================================================

    def _handle_trigger(self, control, value):

        last = self.trigger_last_value.get(control, 0)

        if value > last:
            self.trigger_last_value[control] = value
            return {
                "type": "CC_ACTION",
                "cc": CC_R2 if control == "R2" else CC_L2,
                "value": value
            }

        self.trigger_last_value[control] = value
        return None

    # ==========================================================
    # Stick Core
    # ==========================================================

    def _handle_stick(self, side, control, value):

        # Update stored values
        if control.endswith("_X"):
            self.stick_values[side]["X"] = value
        else:
            self.stick_values[side]["Y"] = value

        mode = LEFT_STICK_MODE if side == "LEFT" else RIGHT_STICK_MODE

        if mode == "2CC":
            return self._handle_2cc(side, control, value)

        if mode.startswith("RADIAL"):
            return self._handle_radial(side, mode)

        return None

    # ==========================================================
    # 2CC Mode (Directional Latching)
    # ==========================================================

    def _handle_2cc(self, side, control, value):

        axis = "X" if control.endswith("_X") else "Y"
        key = f"{side}_{axis}"

        last = self.stick_last_value[key]
        center = 64

        send = False

        # Moving away from center (upper side)
        if value > (center + AXIS_THRESHOLD) and value > last:
            send = True

        # Moving away from center (lower side)
        elif value < (center - AXIS_THRESHOLD) and value < last:
            send = True

        if not send:
            self.stick_last_value[key] = value
            return None

        # Decide CC number
        if side == "LEFT":
            cc = CC_LEFT_STICK_X if axis == "X" else CC_LEFT_STICK_Y
        else:
            self.stick_last_value[key] = value
            return None

        self.stick_last_value[key] = value

        return {
            "type": "CC_ACTION",
            "cc": cc,
            "value": value
        }

    # ==========================================================
    # Radial Mode (Fully Declarative Output)
    # ==========================================================

    def _handle_radial(self, side, mode):

        x = self.stick_values[side]["X"]
        y = self.stick_values[side]["Y"]

        dx = x - 64
        dy = y - 64

        magnitude = math.sqrt(dx * dx + dy * dy)

        previous_output = self.stick_sector_state[side]

        # ------------------------------------------------------
        # DEADZONE
        # ------------------------------------------------------

        if magnitude < 10:
            if previous_output is not None:
                self.stick_sector_state[side] = None
                return ("BUTTON_UP", previous_output)
            return None

        # ------------------------------------------------------
        # ANGLE CALC
        # ------------------------------------------------------

        angle = math.degrees(math.atan2(dy, dx))
        if angle < 0:
            angle += 360

        # Rotate so 1 = 12 o'clock
        angle = (angle - 90) % 360

        divisions = int(mode.split("_")[1])
        sector_size = 360 / divisions

        # Cardinal alignment
        angle = (angle + (sector_size / 2)) % 360

        sector = int(angle // sector_size) + 1  # 1-based

        # ------------------------------------------------------
        # Resolve Output From Config
        # ------------------------------------------------------

        if side == "LEFT":
            output = LEFT_RADIAL_OUTPUTS.get(sector)
        else:
            output = RIGHT_RADIAL_OUTPUTS.get(sector)

        if output is None:
            return None

        # ------------------------------------------------------
        # CENTER LATCH MODE
        # ------------------------------------------------------

        if RADIAL_REQUIRE_CENTER:
            if previous_output is None:
                self.stick_sector_state[side] = output
                return ("BUTTON_DOWN", output)
            return None

        # ------------------------------------------------------
        # FREE-SLIDE MODE
        # ------------------------------------------------------

        if previous_output != output:

            # Release old
            if previous_output is not None:
                self.stick_sector_state[side] = output
                return [
                    ("BUTTON_UP", previous_output),
                    ("BUTTON_DOWN", output),
                ]

            # First press
            self.stick_sector_state[side] = output
            return ("BUTTON_DOWN", output)

        return None


    def _resolve_button_output(self, layer, control):

        output = self.layer_outputs.get(layer, {}).get(control)

        if not (isinstance(output, tuple) and len(output) == 2):
            return output

        output_type, value = output

        if output_type != CC_ACTION or not isinstance(value, str):
            return output

        cc_definition = CC_ACTION_MAP.get(value)
        if cc_definition is None:
            return None

        return (output_type, cc_definition)

    # ==========================================================
    # Public API
    # ==========================================================

    def translate(self, event):
        """
        Converts ControllerEvent into:

        - None
        - (type, value) tuple
        - structured CC dict
        - list of ((type, value), new_event)
        """

        layer = self.state.get_active_layer()

        # --------------------------------------------------
        # AXIS EVENTS
        # --------------------------------------------------

        if event.type == "AXIS_CHANGE":

            result = self._handle_axis(event.control, event.value)

            if result is None:
                return None

            # Multiple digital events (radial switch)
            if isinstance(result, list):
                actions = []
                for fake_type, output in result:
                    new_event = type(event)(fake_type, event.control, None)
                    actions.append((output, new_event))
                return actions

            # Single digital event
            if isinstance(result, tuple):
                fake_type, output = result
                event.type = fake_type
                return output

            # Continuous CC dict
            return result

        # --------------------------------------------------
        # BUTTON EVENTS
        # --------------------------------------------------

        if event.type in ("BUTTON_DOWN", "BUTTON_UP"):
            return self._resolve_button_output(layer, event.control)

        return None
