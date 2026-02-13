# =============================
# Global Configuration
# =============================

# -------------------------
# MIDI
# -------------------------

MIDI_PORT_NAME = "DualSenseToDAW 2"

# 0–15 internally (0 = MIDI Channel 1)
MIDI_CHANNEL = 0


# -------------------------
# Controller Polling
# -------------------------

POLL_FREQUENCY = 200
POLL_INTERVAL = 1 / POLL_FREQUENCY


# -------------------------
# Axis Processing
# -------------------------

# Stick deadzone (0.0–1.0)
STICK_DEADZONE = 0.08

# Minimum change before emitting AXIS_CHANGE
AXIS_THRESHOLD = 2

# Direction trigger thresholds (0–127 range)
AXIS_HIGH_THRESHOLD = 96
AXIS_LOW_THRESHOLD  = 32


# -------------------------
# Stick Modes
# -------------------------

LEFT_STICK_MODE  = "2CC"       # "2CC", "RADIAL_4", "RADIAL_8", "RADIAL_12"
RIGHT_STICK_MODE = "RADIAL_12"


# -------------------------
# Radial Behaviour
# -------------------------

RADIAL_REQUIRE_CENTER = False   # True = must return to center


# -------------------------
# Sensitivity Curves
# -------------------------

# Options: "linear", "expo", "log"
STICK_CURVE = "linear"
TRIGGER_CURVE = "linear"

# For future exponential scaling
EXPO_STRENGTH = 0.5


# -------------------------
# Default Layers
# -------------------------

BASE_LAYER_NAME = "BASE"
MOD_LAYER_NAME  = "MOD"
TOGGLE_LAYER_NAME = "TOGGLE"


# -------------------------
# Timing Constants
# -------------------------

# Prevent axis spam when used as directional buttons
AXIS_REPEAT_DELAY = 0.15  # seconds


# -------------------------
# Default CC Assignments
# -------------------------

CC_LEFT_STICK_X = 117
CC_LEFT_STICK_Y = 118
CC_R2 = 7
CC_L2 = 8


# =============================
# Output Types (Hybrid System)
# =============================

NOTE_ACTION = "NOTE_ACTION"
CC_ACTION   = "CC_ACTION"
MCU_ACTION  = "MCU_ACTION"


# =============================
# Layer Output Definitions
# =============================

# BASE Layer
BASE_OUTPUTS = {

    # Performance Notes
    "TRIANGLE": (NOTE_ACTION, 60),
    "CROSS":    (NOTE_ACTION, 61),
    "CIRCLE":   (NOTE_ACTION, 62),
    "SQUARE":   (NOTE_ACTION, 63),

    # MCU Transport
    "DPAD_UP":    (MCU_ACTION, "PLAY"),
    "DPAD_DOWN":  (MCU_ACTION, "STOP"),
    "DPAD_LEFT":  (MCU_ACTION, "REWIND"),
    "DPAD_RIGHT": (MCU_ACTION, "FORWARD"),

    "L1": (MCU_ACTION, "LOOP"),
    "R1": (MCU_ACTION, "RECORD"),

    # Optional extra buttons
    "SHARE":   (NOTE_ACTION, 70),
    "OPTIONS": (NOTE_ACTION, 71),
}


# MOD Layer
MOD_OUTPUTS = {

    "TRIANGLE": (NOTE_ACTION, 64),
    "CROSS":    (NOTE_ACTION, 65),
    "CIRCLE":   (NOTE_ACTION, 66),
    "SQUARE":   (NOTE_ACTION, 67),

    "DPAD_UP":    (MCU_ACTION, "PLAY"),
    "DPAD_DOWN":  (MCU_ACTION, "STOP"),
    "DPAD_LEFT":  (MCU_ACTION, "REWIND"),
    "DPAD_RIGHT": (MCU_ACTION, "FORWARD"),

    "L1": (MCU_ACTION, "LOOP"),
    "R1": (MCU_ACTION, "RECORD"),

    "SHARE":   (NOTE_ACTION, 72),
    "OPTIONS": (NOTE_ACTION, 73),
}


# =============================
# Radial Output Definitions
# =============================

# LEFT Stick Radial
LEFT_RADIAL_OUTPUTS = {
    1: (NOTE_ACTION, 60),
    2: (NOTE_ACTION, 61),
    3: (NOTE_ACTION, 62),
    4: (NOTE_ACTION, 63),
    5: (NOTE_ACTION, 64),
    6: (NOTE_ACTION, 65),
    7: (NOTE_ACTION, 66),
    8: (NOTE_ACTION, 67),
    9: (NOTE_ACTION, 68),
    10: (NOTE_ACTION, 69),
    11: (NOTE_ACTION, 70),
    12: (NOTE_ACTION, 71),
}


# RIGHT Stick Radial
RIGHT_RADIAL_OUTPUTS = {
    1: (NOTE_ACTION, 72),
    2: (NOTE_ACTION, 73),
    3: (NOTE_ACTION, 74),
    4: (NOTE_ACTION, 75),
    5: (NOTE_ACTION, 76),
    6: (NOTE_ACTION, 77),
    7: (NOTE_ACTION, 78),
    8: (NOTE_ACTION, 79),
    9: (NOTE_ACTION, 80),
    10: (NOTE_ACTION, 81),
    11: (NOTE_ACTION, 82),
    12: (NOTE_ACTION, 83),
}
