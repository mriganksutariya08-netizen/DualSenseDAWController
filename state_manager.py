# =============================
# State Manager
# =============================
from config import BASE_LAYER_NAME, MOD_LAYER_NAME, TOGGLE_LAYER_NAME

class StateManager:
    """
    Handles mode logic and modifiers.
    Does NOT know about MIDI or mappings.
    Only answers: "What layer am I in?"
    """

    def __init__(self):
        # Modifier state
        self.modifier_held = False   # e.g. R3

        # Layer system
        self.base_layer = BASE_LAYER_NAME
        self.mod_layer = MOD_LAYER_NAME

        self.active_layer = self.base_layer

        # Optional future support
        self.toggle_enabled = False
        self.toggled = False

    # -------------------------
    # Public API
    # -------------------------

    def update(self, event):
        """
        Update internal state based on controller event.
        """

        # -------------------------
        # Modifier Hold Logic (R3)
        # -------------------------

        if event.type == "BUTTON_DOWN" and event.control == "R3":
            self.modifier_held = True
            self._recompute_layer()

        elif event.type == "BUTTON_UP" and event.control == "R3":
            self.modifier_held = False
            self._recompute_layer()
        elif event.type == "BUTTON_DOWN" and event.control == "L3":
            self.modifier_held = True
            self._recompute_layer()

        elif event.type == "BUTTON_UP" and event.control == "L3":
            self.modifier_held = False
            self._recompute_layer()

        # -------------------------
        # Future: Toggle Logic
        # -------------------------

        if self.toggle_enabled:
            if event.type == "BUTTON_DOWN" and event.control == "SHARE":
                self.toggled = not self.toggled
                self._recompute_layer()

    # -------------------------

    def get_active_layer(self):
        return self.active_layer

    # -------------------------
    # Internal
    # -------------------------

    def _recompute_layer(self):
        """
        Decides which layer is active.
        Priority:
        1. Modifier held
        2. Toggle
        3. Base
        """

        if self.modifier_held:
            self.active_layer = self.mod_layer

        elif self.toggle_enabled and self.toggled:
            self.active_layer = "TOGGLE"

        else:
            self.active_layer = self.base_layer
