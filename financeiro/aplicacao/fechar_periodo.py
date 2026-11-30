from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.repositorio_conta import RepositorioConta
from financeiro.dominio.repositorio_lancamento import RepositorioLancamento


class FecharPeriodo:
    def __init__(
        self,
        repo_conta: RepositorioConta,
        repo_lancamento: RepositorioLancamento,
    ) -> None:
        self._repo_conta = repo_conta
        self._repo_lancamento = repo_lancamento

    def executar(self, id_conta: int, periodo: str) -> Fechamento:
        conta = self._repo_conta.obter(id_conta)
        abertos = [l for l in self._repo_lancamento.listar() if not l.fechado]
        fechamento = conta.fechar_periodo(periodo, abertos)

        for lancamento in abertos:
            lancamento.fechado = True
            self._repo_lancamento.atualizar(lancamento)

        self._repo_conta.atualizar(conta)
        return fechamento