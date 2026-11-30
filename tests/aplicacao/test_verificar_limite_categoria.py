import pytest
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)


class TestVerificarLimiteCategoria:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.cat_salario = CategoriaReceita(nome="SALARIO")
        self.repo_lancamento = RepositorioLancamentoMemoria()

        self.caso_de_uso = VerificarLimiteCategoria(
            repo_lancamento=self.repo_lancamento
        )

    def test_excedeu_gasto_max(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 300, "2026-08-21")
        self.repo_lancamento.adicionar(d1)
        assert self.caso_de_uso.executar(self.cat_alimentacao) is False

        d2 = Despesa(self.cat_alimentacao, 250, "2026-08-21")
        self.repo_lancamento.adicionar(d2)
        assert self.caso_de_uso.executar(self.cat_alimentacao) is True

    def test_excedeu_gasto_max_com_categoria_invalida_falha(self) -> None:
        with pytest.raises(ValueError, match="Essa categoria não possui gasto máximo"):
            self.caso_de_uso.executar(self.cat_salario)