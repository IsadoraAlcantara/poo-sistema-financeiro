from abc import ABC, abstractmethod
from enum import Enum
from financeiro.dominio.formato_extrato import ExtratoBrutoDTO


class OpcoesFormatoExtrato(Enum):
    OFX = "ofx"
    CSV = "csv"
    JSON = "json"


class Leitor(ABC):
    @abstractmethod
    def ler(
        self, caminho_arquivo: str, formato: OpcoesFormatoExtrato, **dados
    ) -> ExtratoBrutoDTO:
        pass