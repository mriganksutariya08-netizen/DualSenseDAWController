import time

from config import POLL_INTERVAL
from controller import DualSenseController
from midi_engine import MidiEngine
from state_manager import StateManager
from mapping import MappingEngine
from actions import ActionExecutor


# =============================

def main():

    controller = DualSenseController()
    midi = MidiEngine()
    state = StateManager()
    mapping = MappingEngine(state)
    executor = ActionExecutor(midi)

    print("DualSense → Action Engine running...")

    try:
        while True:

            events = controller.poll()

            for event in events:

                # 1️⃣ Update layer state (modifier logic etc.)
                state.update(event)

                # 2️⃣ Translate controller event → logical action
                action = mapping.translate(event)

                # 3️⃣ Execute logical action → MIDI
                if isinstance(action, list):
                    for logical_action, new_event in action:
                        executor.execute(logical_action, new_event)
                else:
                    executor.execute(action, event)

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("Shutting down...")

    finally:
        midi.close()


# =============================

if __name__ == "__main__":
    main()
