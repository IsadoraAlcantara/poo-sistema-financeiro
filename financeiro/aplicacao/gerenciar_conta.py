from financeiro.dominio.conta import Conta
from financeiro.dominio.repositorio_conta import RepositorioConta


class GerenciarConta:
    def __init__(self, repo_conta: RepositorioConta) -> None:
        self._repo_conta = repo_conta

    def criar(self, conta: Conta) -> None:
        self._repo_conta.adicionar(conta)

    def obter(self, id_conta: int) -> Conta:
        return self._repo_conta.obter(id_conta)