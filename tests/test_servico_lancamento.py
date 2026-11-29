from financeiro.servico_lancamento import ServicoLancamento
from financeiro.conta import Conta
from financeiro.categoria_despesa import CategoriaDespesa
from financeiro.categoria_receita import CategoriaReceita
from financeiro.despesa import Despesa
from financeiro.repositorio_lancamento_memoria import RepositorioLancamentoMemoria


class TestServicoLancamento:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.cat_internet = CategoriaDespesa(nome="INTERNET", gasto_max=500)
        self.cat_salario = CategoriaReceita(nome="SALARIO")
        self.conta = Conta()
        self.repositorio = RepositorioLancamentoMemoria
        self.servico_lancamento = ServicoLancamento(repositorio=self.repositorio)

    def test_registra_lancamento(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d1)
        assert len(self.conta.lancamentos) == 1
        assert self.conta._saldo == -400

    def test_total_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_alimentacao, 200, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d1)
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d2)

        assert (
            self.servico_lancamento.calcular_total_lancamentos_por_categoria(self.cat_alimentacao)
            == -600
        )

    def test_listagem_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_internet, 200, "2026-08-20")
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d1)
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d2)

        lancamentos_alimentacao = self.servico_lancamento.listar_lancamento_por_categoria(
            self.cat_alimentacao
        )

        assert len(lancamentos_alimentacao) == 1
        assert d1 in lancamentos_alimentacao
        assert d2 not in lancamentos_alimentacao

    def test_categoria_vazia(self) -> None:
        assert self.servico_lancamento.listar_lancamento_por_categoria(self.cat_internet) == []
        assert (
            self.servico_lancamento.calcular_total_lancamentos_por_categoria(self.cat_internet) == 0
        )

    def test_excedeu_gasto_max(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 300, "2026-08-21")
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d1)
        assert self.servico_lancamento.excedeu_gasto_max(self.cat_alimentacao) is False

        d2 = Despesa(self.cat_alimentacao, 250, "2026-08-21")
        self.servico_lancamento.registrar_lancamento(conta=self.conta, lancamento=d2)
        assert self.servico_lancamento.excedeu_gasto_max(self.cat_alimentacao) is True

    def test_excedeu_gasto_max_com_categoria_invalida(self) -> None:
        try:
            self.servico_lancamento.excedeu_gasto_max(self.cat_salario)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass
