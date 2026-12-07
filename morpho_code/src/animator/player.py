from typing import

from numpy import block
from .recorder import Recorder
from pdi import MorphStep

class Player:
    def __init__(self, tape: list[Recorder]):
        if not parts:
            Raise ValueError("Player class should have a steps list to run")

        self.parts: list[Recorder] = tape
        self._steps_index: int = 0
        self._part_index: int = 0
        self._speed: float = 0
        self._playing: bool = False

    def play(self):
        pass

    def pause(self):
        pass

    def advance(self):
        pass

    def go_back(self):
        pass

    def skip_foward(self):
        pass

    def skip_back(self):
        pass

    def select_iteration(self):
        pass

    def go_to_end(self):
        pass

    def go_to_start(self):
        pass

    def go_to_critical_points(self):
        pass

    def set_speed(self, fps: float):
        pass

    def change_parts(self):
        pass
