from abc import ABC, abstractmethod
from enum import Enum
from financeiro.dominio.importador_banco import ImportadorBanco


class OpcoesBanco(Enum):
    INTER = "inter"
    ITAU = "itau"


class CriadorImportador(ABC):
    @abstractmethod
    def criar(self, banco: OpcoesBanco) -> ImportadorBanco:
        pass