from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.conciliacao import Conciliacao


class TestConciliacaoBancaria:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa("ALIMENTACAO", 1000)
        self.cat_transporte = CategoriaDespesa("TRANSPORTE", 500)

    def test_conciliacao_correta(self):
        aplicacao = Conta()
        d1 = Despesa(self.cat_alimentacao, 120, "2026-08-10")
        d2 = Despesa(self.cat_alimentacao, 80, "2026-08-15")
        aplicacao.atualizar_saldo(d1.valor)
        aplicacao.atualizar_saldo(d2.valor)
        lancamento_origem = [d1, d2]

        extrato_banco = Conta()
        d1 = Despesa(self.cat_alimentacao, 100, "2026-08-10")
        d2 = Despesa(self.cat_transporte, 100, "2026-08-15")
        extrato_banco.atualizar_saldo(d1.valor)
        extrato_banco.atualizar_saldo(d2.valor)
        lancamento_destino = [d1, d2]

        conciliador = Conciliacao(lancamento_origem, lancamento_destino)

        assert conciliador.total_origem() == -200
        assert conciliador.total_destino() == -200
        assert conciliador.diferenca() == 0
        assert conciliador.validar() is True

    def test_conciliacao_falha(self):
        aplicacao = Conta()
        d1 = Despesa(self.cat_alimentacao, 100, "2026-08-10")
        aplicacao.atualizar_saldo(d1.valor)
        lancamento_origem = [d1]

        extrato_banco = Conta()
        d2 = Despesa(self.cat_alimentacao, 140, "2026-08-10")
        extrato_banco.atualizar_saldo(d2.valor)
        lancamento_destino = [d2]

        conciliador = Conciliacao(lancamento_origem, lancamento_destino)

        try:
            conciliador.validar()
            assert (
                False
            ), "Deveria ter lançado ConciliacaoErro por divergência de valores"
        except ValueError:
            pass
