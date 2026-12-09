from .recorder import Recorder
from pdi import MorphStep


class Player:
    def __init__(self, parts: list[Recorder]):
        if not parts:
            raise ValueError("Player class should have a steps list to run")

        self.parts: list[Recorder] = parts
        self._steps_index: int = 0
        self._part_index: int = 0
        self._speed: float = 1.0
        self._playing: bool = False

    @property
    def current_step(self) -> MorphStep:
        return self.parts[self._part_index].tape[self.step_index]

    @property
    def current_part(self) -> Recorder:
        return self.parts[self.part_index]

    @property
    def part_index(self) -> int:
        return self._part_index

    @property
    def step_index(self) -> int:
        return self._steps_index

    @property
    def is_playing(self) -> bool:
        return self._playing

    @property
    def at_start(self) -> bool:
        return self.step_index == 0

    @property
    def at_end(self) -> bool:
        return self.step_index == len(self.current_part.tape) - 1

    @property
    def speed(self) -> float:
        return self._speed

    @property
    def total_steps(self) -> int:
        return len(self.current_part.tape)

    def play(self) -> None:
        if self.at_end:
            return
        self._playing = True

    def pause(self) -> None:
        self._playing = False

    def set_speed(self, steps_ps: float):
        """Controls how fast play() auto-advances. UI uses this for its timer."""
        if steps_ps <= 0:
            raise ValueError("Speed must be positive.")
        self._speed = steps_ps

    # avança um passo no processo da operação
    def advance(self):
        if self.at_end:
            return None

        self._steps_index += 1
        return self.parts[self.part_index].tape[self.step_index]

    def go_back(self):
        if self.at_start:
            return None

        self._steps_index -= 1
        return self.parts[self.part_index].tape[self.step_index]

    def skip_forward(self):
        if self.at_end:
            return None

        self._steps_index = min(self._steps_index + 5, len(self.current_part.tape) - 1)

    def skip_back(self):
        if self.at_start:
            return None

        self._steps_index = max(self._steps_index - 5, 0)

    def select_iteration(self, i: int):
        if i >= 0 and i <= len(self.parts[self.part_index].tape):
            self._steps_index = i

        return self.parts[self.part_index].tape[self._steps_index]

    def go_to_end(self):
        if self.at_end:
            return None

        self._steps_index = len(self.current_part.tape) - 1

        return self.parts[self.part_index].tape[self._steps_index]

    def go_to_start(self):
        if self.at_start:
            return None

        self._steps_index = 0

        return self.parts[self.part_index].tape[self._steps_index]

    def go_to_critical_points(self):
        pass

    def change_parts(self, part_index: int) -> None:
        if not 0 <= part_index < len(self.parts):
            raise IndexError(f"Part index {part_index} out of range.")

        self._part_index = part_index
        self._steps_index = 0
        self._playing = False
