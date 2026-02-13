# actions.py

from config import (
    NOTE_ACTION,
    CC_ACTION,
    MCU_ACTION,
)


class ActionExecutor:
    """
    Hybrid Protocol Executor.

    Mapping returns:
        - (NOTE_ACTION, note_number)
        - (CC_ACTION, cc_number)
        - (MCU_ACTION, command_string)
        - structured CC dict for continuous controls
    """

    def __init__(self, midi_engine):
        self.midi = midi_engine

    # ==========================================================
    # Public API
    # ==========================================================

    def execute(self, action, event):
        """
        action: tuple or dict from MappingEngine
        event: original ControllerEvent
        """

        if action is None:
            return

        # ------------------------------------------------------
        # Continuous CC (sticks / triggers)
        # ------------------------------------------------------

        if isinstance(action, dict) and action.get("type") == CC_ACTION:
            self._handle_continuous_cc(action)
            return

        # ------------------------------------------------------
        # Digital Output (Tuple)
        # ------------------------------------------------------

        if isinstance(action, tuple) and len(action) == 2:
            output_type, value = action

            if output_type == NOTE_ACTION:
                self._handle_note(value, event)
                return

            if output_type == CC_ACTION:
                self._handle_digital_cc(value, event)
                return

            if output_type == MCU_ACTION:
                self._send_mcu(value, event)
                return


    def _handle_continuous_cc(self, action):

        self.midi.send_cc(
            action["cc"],
            action["value"],
            channel=action.get("channel"),
        )

    # ==========================================================
    # NOTE ACTION
    # ==========================================================

    def _handle_note(self, note, event):

        if event.type == "BUTTON_DOWN":
            self.midi.send_note_on(note, 127)

        elif event.type == "BUTTON_UP":
            self.midi.send_note_off(note, 0)

    # ==========================================================
    # DIGITAL CC ACTION (Button CC)
    # ==========================================================

    def _handle_digital_cc(self, cc_config, event):

        if isinstance(cc_config, dict):
            cc_number = cc_config["cc"]
            on_value = cc_config.get("on", 127)
            off_value = cc_config.get("off", 0)
            channel = cc_config.get("channel")
        else:
            cc_number = cc_config
            on_value = 127
            off_value = 0
            channel = None

        if event.type == "BUTTON_DOWN":
            self.midi.send_cc(cc_number, on_value, channel=channel)

        elif event.type == "BUTTON_UP":
            self.midi.send_cc(cc_number, off_value, channel=channel)

    # ==========================================================
    # MCU ACTION (Mackie Control Protocol)
    # ==========================================================

    def _send_mcu(self, command, event):

        MCU_NOTE_MAP = {

            # Transport
            "PLAY": 0x5E,  # 94
            "STOP": 0x5D,  # 93
            "RECORD": 0x5F,  # 95
            "REWIND": 0x5B,  # 91
            "FORWARD": 0x5C,  # 92
            "LOOP": 0x56,  # 86
            "PAUSE": 0x57,  # 87

            # Toggle Modes
            "SCRUB": 0x55,  # 85
            "TOGGLE_AUTOMATION": 0x5A,  # 90
            "METRONOME": 0x59,  # 89

            # Track Navigation
            "PREV_TRACK": 0x58,  # 88
            "NEXT_TRACK": 0x54,  # 84

            # Marker / Locator
            "SET_LOC": 0x50,  # 80
            "PREV_LOC": 0x51,  # 81
            "NEXT_LOC": 0x52,  # 82
            "STOP_ALL": 0x53,  # 83

            # Jog / Shuttle (relative wheel)
            "JOG_LEFT": 0x73,  # 115 (example)
            "JOG_RIGHT": 0x74,  # 116

            # Bank / Mode
            "BANK_LEFT": 0x60,  # 96
            "BANK_RIGHT": 0x61,  # 97

            # Fader Touch (if you ever implement)
            "FADER_TOUCH": 0x70,  # 112

            # Cycle / Punch (if supported)
            "PUNCH_IN": 0x6F,  # 111
            "PUNCH_OUT": 0x6E,  # 110
        }

        if command not in MCU_NOTE_MAP:
            return

        note = MCU_NOTE_MAP[command]

        if event.type == "BUTTON_DOWN":
            self.midi.send_note_on(note, 127)

        elif event.type == "BUTTON_UP":
            self.midi.send_note_off(note, 0)
