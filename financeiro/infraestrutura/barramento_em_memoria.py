from collections import defaultdict
from typing import Any
from financeiro.aplicacao.barramento_eventos import BarramentoDeEventos, Manipulador


class BarramentoEmMemoria(BarramentoDeEventos):
    def __init__(self) -> None:
        self._inscritos: dict[type, list[Manipulador]] = defaultdict(list)

    def inscrever(self, tipo_evento: type, manipulador: Manipulador) -> None:
        self._inscritos[tipo_evento].append(manipulador)

    def publicar(self, evento: Any) -> None:
        for manipulador in self._inscritos[type(evento)]:
            manipulador(evento)