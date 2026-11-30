from financeiro.aplicacao.consultar_lancamentos import ConsultarLancamentos
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.despesa import Despesa
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)


class TestConsultarLancamentos:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.cat_internet = CategoriaDespesa(nome="INTERNET", gasto_max=500)

        self.repo_lancamento = RepositorioLancamentoMemoria()
        self.consultar_lancamentos = ConsultarLancamentos(
            repo_lancamento=self.repo_lancamento
        )

    def test_total_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_alimentacao, 200, "2026-08-20")
        self.repo_lancamento.adicionar(d1)
        self.repo_lancamento.adicionar(d2)

        assert (
            self.consultar_lancamentos.calcular_total_por_categoria(
                self.cat_alimentacao
            )
            == -600
        )

    def test_listagem_por_categoria(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        d2 = Despesa(self.cat_internet, 200, "2026-08-20")
        self.repo_lancamento.adicionar(d1)
        self.repo_lancamento.adicionar(d2)

        lancamentos_alimentacao = self.consultar_lancamentos.listar_por_categoria(
            self.cat_alimentacao
        )

        assert len(lancamentos_alimentacao) == 1
        assert d1 in lancamentos_alimentacao
        assert d2 not in lancamentos_alimentacao

    def test_ignora_lancamentos_fechados(self) -> None:
        d_aberto = Despesa(self.cat_alimentacao, 100, "2026-08-20")
        d_fechado = Despesa(self.cat_alimentacao, 300, "2026-08-20")
        d_fechado.fechado = True

        self.repo_lancamento.adicionar(d_aberto)
        self.repo_lancamento.adicionar(d_fechado)

        assert (
            self.consultar_lancamentos.calcular_total_por_categoria(
                self.cat_alimentacao
            )
            == -100
        )

    def test_categoria_vazia(self) -> None:
        assert self.consultar_lancamentos.listar_por_categoria(self.cat_internet) == []
        assert (
            self.consultar_lancamentos.calcular_total_por_categoria(self.cat_internet)
            == 0
        )