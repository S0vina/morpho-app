from pdi import MorphStep
from typing import Iterator


class Recorder:
    def __init__(self) -> None:
        self._tape: list[MorphStep] = []

    @property
    def tape(self):
        """Returns Tape"""
        return self._tape

    def record(self, cam: Iterator[MorphStep]):
        self._tape = list(cam)
