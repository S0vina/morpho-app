from pdi import MorphStep
from typing import Iterator


class Recorder:
    def __init__(self) -> None:
        self.tape: list[MorphStep] = []

    def record(self, cam: Iterator[MorphStep]):
        self.tape = list(cam)
