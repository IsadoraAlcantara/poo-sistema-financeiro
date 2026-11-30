from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

Manipulador = Callable[[Any], None]


class BarramentoDeEventos(ABC):
    @abstractmethod
    def inscrever(self, tipo_evento: type, manipulador: Manipulador) -> None:
        pass

    @abstractmethod
    def publicar(self, evento: Any) -> None:
        pass