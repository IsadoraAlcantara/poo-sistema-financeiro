from financeiro.dominio.repositorio_conta import RepositorioConta, ContaNaoEncontradaError
from financeiro.dominio.conta import Conta


class RepositorioContaMemoria(RepositorioConta):
    def __init__(self) -> None:
        self._contas: list[Conta] = []
        self._proximo_id = 1

    def adicionar(self, conta: Conta) -> None:
        if conta.id is None:
            conta.atribuir_id(self._proximo_id)
            self._proximo_id += 1
        self._contas.append(conta)

    def obter(self, id_conta: int) -> Conta | None:
        for conta in self._contas:
            if conta.id == id_conta:
                return conta
        raise ContaNaoEncontradaError(f"Conta {id_conta} nao encontrada")

    def listar(self) -> list[Conta]:
        return list(self._contas)

    def atualizar(self, conta: Conta) -> None:
        for i, item in enumerate(self._contas):
            if item.id == conta.id:
                self._contas[i] = conta
                return
        raise ContaNaoEncontradaError(f"Conta {conta.id} nao encontrada")