import mido
from config import MIDI_PORT_NAME, MIDI_CHANNEL


class MidiEngine:
    def __init__(self, port_name=None, channel=None):

        self.port_name = port_name or MIDI_PORT_NAME

        self.channel = self._clamp_channel(
            MIDI_CHANNEL if channel is None else channel
        )

        try:
            self.port = mido.open_output(self.port_name)
        except IOError:
            raise RuntimeError(f"MIDI port '{self.port_name}' not found.")

    # -------------------------
    # Utility
    # -------------------------

    def _clamp_7bit(self, value):
        """Ensure value is within 0–127."""
        return max(0, min(127, int(value)))

    def _clamp_channel(self, channel):
        """Ensure channel is within 0–15."""
        return max(0, min(15, int(channel)))

    # -------------------------
    # Public API
    # -------------------------

    def set_channel(self, channel):
        """Change active MIDI channel."""
        self.channel = self._clamp_channel(channel)

    def send_cc(self, cc_number, value, channel=None):
        """Send Control Change, optionally overriding channel."""
        msg = mido.Message(
            "control_change",
            channel=self.channel if channel is None else self._clamp_channel(channel),
            control=self._clamp_7bit(cc_number),
            value=self._clamp_7bit(value),
        )
        self.port.send(msg)

    def send_note_on(self, note, velocity=127):
        """Send Note On."""
        msg = mido.Message(
            "note_on",
            channel=self.channel,
            note=self._clamp_7bit(note),
            velocity=self._clamp_7bit(velocity),
        )
        self.port.send(msg)

    def send_note_off(self, note, velocity=0):
        """Send Note Off."""
        msg = mido.Message(
            "note_off",
            channel=self.channel,
            note=self._clamp_7bit(note),
            velocity=self._clamp_7bit(velocity),
        )
        self.port.send(msg)

    def send_program_change(self, program):
        """Send Program Change."""
        msg = mido.Message(
            "program_change",
            channel=self.channel,
            program=self._clamp_7bit(program),
        )
        self.port.send(msg)

    # -------------------------
    # Cleanup
    # -------------------------

    def close(self):
        """Close MIDI port safely."""
        if self.port:
            self.port.close()
            self.port = None
