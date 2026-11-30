from financeiro.dominio.categoria import Categoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita


class TestCategoria:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(
            "ALIMENTACAO", gasto_max=500
        )
        self.cat_salario = CategoriaReceita("SALARIO")

    def test_categoria_abstrata_e_heranca(self):
        assert isinstance(self.cat_alimentacao, Categoria)
        assert isinstance(self.cat_salario, Categoria)

        assert self.cat_alimentacao.nome == "ALIMENTACAO"
        assert self.cat_alimentacao.gasto_max == 500
        assert self.cat_salario.nome == "SALARIO"

    def test_verifica_se_possui_limite(self):
        assert self.cat_alimentacao.possui_limite()
        assert self.cat_salario.possui_limite() == False
