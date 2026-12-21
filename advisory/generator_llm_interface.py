"""LLM generator interface (specified, not executed)."""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMGeneratorInterface(ABC):
    """This interface is specified for future work. No LLM is instantiated or
    called in this repository. The template-based generator is the reproducible
    path used in all CI runs and in the paper."""

    @abstractmethod
    def generate(self, prompt: str, context: list) -> str:
        raise NotImplementedError("LLM generator is not implemented in this repository.")


class LLMGeneratorStub(LLMGeneratorInterface):
    def generate(self, prompt: str, context: list) -> str:
        raise NotImplementedError("LLM generator is not implemented in this repository.")
