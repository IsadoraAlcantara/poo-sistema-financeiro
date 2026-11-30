from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class TransacaoDTO:
    categoria: str
    data: str
    valor: float


@dataclass
class ExtratoBrutoDTO:
    data_inicio: str
    data_fim: str
    transacoes: list[TransacaoDTO]


class FormatoExtrato(ABC):

    def __init__(
        self,
        caminho_arquivo: str,
    ) -> None:
        self._caminho_arquivo = caminho_arquivo

    @abstractmethod
    def ler_extrato(self) -> ExtratoBrutoDTO:
        pass
