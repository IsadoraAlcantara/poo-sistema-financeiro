from abc import ABC, abstractmethod


class Documento(ABC):

    @abstractmethod
    def adicionar_cabecalho(self, titulo: str) -> None:
        pass

    @abstractmethod
    def adicionar_corpo(self, dados: list[str]) -> None:
        pass

    @abstractmethod
    def adicionar_rodape(self, rodape: str) -> None:
        pass

    @abstractmethod
    def salvar(self, nome_arquivo) -> None:
        pass
