from abc import ABC, abstractmethod
from financeiro.dominio.lancamento import Lancamento

class LancamentoNaoEncontradoError(Exception):
    pass


class RepositorioLancamento(ABC):

    @abstractmethod
    def adicionar(self, lancamento: Lancamento) -> None: ...

    @abstractmethod
    def obter(self, id: int) -> Lancamento: ...

    @abstractmethod
    def listar(self) -> list[Lancamento]: ...

    @abstractmethod
    def atualizar(self, lancamento: Lancamento) -> None:
        """Registra as mudancas feitas em um lancamento que ja foi guardado."""
