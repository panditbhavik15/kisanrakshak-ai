"""Bounded review budget for expert escalation.

window_size and max_reviews_per_window are illustrative.
"""

from typing import Any


class ReviewBudget:
    """Sliding-window review budget."""

    def __init__(self, window_size: int, max_reviews_per_window: int):
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        if max_reviews_per_window < 0 or max_reviews_per_window > window_size:
            raise ValueError("max_reviews_per_window must be in [0, window_size]")
        self.window_size = window_size
        self.max_reviews_per_window = max_reviews_per_window
        self._window_start = 0
        self._used = 0

    def reset_window_if_needed(self, timestep_index: int) -> None:
        if timestep_index < self._window_start or timestep_index >= self._window_start + self.window_size:
            self._window_start = (timestep_index // self.window_size) * self.window_size
            self._used = 0

    def try_consume(self, priority: float = 0.0) -> tuple[bool, dict]:
        if self._used < self.max_reviews_per_window:
            self._used += 1
            granted = True
        else:
            granted = False
        state = self.state()
        return granted, state

    def state(self) -> dict:
        return {
            "window_start": self._window_start,
            "used": self._used,
            "remaining": self.max_reviews_per_window - self._used,
            "max": self.max_reviews_per_window,
        }
