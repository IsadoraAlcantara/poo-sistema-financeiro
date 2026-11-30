from abc import ABC, abstractmethod
from financeiro.dominio.lancamento import Lancamento


class ObservadorDeLancamento(ABC):
    @abstractmethod
    def atualizar(self, lancamento: Lancamento) -> None:
        pass