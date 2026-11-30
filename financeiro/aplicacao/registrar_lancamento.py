from financeiro.aplicacao.observador_lancamento import ObservadorDeLancamento
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.repositorio_conta import RepositorioConta
from financeiro.dominio.repositorio_lancamento import RepositorioLancamento


class RegistrarLancamento:
    def __init__(
        self,
        repo_lancamento: RepositorioLancamento,
        repo_conta: RepositorioConta,
    ) -> None:
        self._repo_lancamento = repo_lancamento
        self._repo_conta = repo_conta
        self._observadores: list[ObservadorDeLancamento] = []

    def adicionar_observador(self, observador: ObservadorDeLancamento) -> None:
        self._observadores.append(observador)

    def remover_observador(self, observador: ObservadorDeLancamento) -> None:
        self._observadores.remove(observador)

    def executar(self, id_conta: int, lancamento: Lancamento) -> None:
        conta = self._repo_conta.obter(id_conta)
        self._repo_lancamento.adicionar(lancamento)
        conta.atualizar_saldo(lancamento.valor)
        self._repo_conta.atualizar(conta)

        for observador in self._observadores:
            observador.atualizar(lancamento)