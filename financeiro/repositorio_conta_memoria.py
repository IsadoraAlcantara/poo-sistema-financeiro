from financeiro.repositorio_conta import RepositorioConta
from financeiro.conta import Conta


class RepositorioContaMemoria(RepositorioConta):
    def __init__(self) -> None:
        self._contas: list[Conta] = []

    def adicionar(self, conta: Conta) -> None:
        self._contas.append(conta)

    def obter(self, id_conta: int) -> Conta | None:
        return next((c for c in self._contas if c.id == id_conta), None)

    def listar(self) -> list[Conta]:
        return list(self._contas)

    def atualizar(self, conta: Conta) -> None:
        for i, item in enumerate(self._contas):
            if item.id == conta.id:
                self._contas[i] = conta
                return
        raise ValueError("Conta não encontrada para atualização.")