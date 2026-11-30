from abc import ABC, abstractmethod
from financeiro.dominio.conta import Conta

class ContaNaoEncontradaError(Exception):
    pass


class RepositorioConta(ABC):
    @abstractmethod
    def adicionar(self, conta: Conta) -> None:
        pass

    @abstractmethod
    def obter(self, id_conta: int) -> Conta:
        pass

    @abstractmethod
    def listar(self) -> list[Conta]:
        pass

    @abstractmethod
    def atualizar(self, conta: Conta) -> None:
        pass