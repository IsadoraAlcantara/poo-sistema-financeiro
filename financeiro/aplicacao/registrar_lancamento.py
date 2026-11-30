from financeiro.aplicacao.barramento_eventos import BarramentoDeEventos
from financeiro.dominio.eventos import LancamentoRegistrado
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.repositorio_conta import RepositorioConta
from financeiro.dominio.repositorio_lancamento import RepositorioLancamento


class RegistrarLancamento:
    def __init__(
        self,
        repo_lancamento: RepositorioLancamento,
        repo_conta: RepositorioConta,
        barramento: BarramentoDeEventos,
    ) -> None:
        self._repo_lancamento = repo_lancamento
        self._repo_conta = repo_conta
        self._barramento = barramento

    def executar(self, id_conta: int, lancamento: Lancamento) -> None:
        conta = self._repo_conta.obter(id_conta)
        self._repo_lancamento.adicionar(lancamento)
        conta.atualizar_saldo(lancamento.valor)
        self._repo_conta.atualizar(conta)

        self._barramento.publicar(
            LancamentoRegistrado(id_conta=id_conta, lancamento=lancamento)
        )