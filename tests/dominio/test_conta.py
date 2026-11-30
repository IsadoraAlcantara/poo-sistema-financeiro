from financeiro.dominio.conta import Conta
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa


class TestConta:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(
            nome="ALIMENTACAO", gasto_max=500
        )
        self.cat_internet = CategoriaDespesa(
            nome="INTERNET", gasto_max=500
        )
        self.cat_salario = CategoriaReceita(nome="SALARIO")
        self.conta = Conta()

    def test_conta_inicial_vazia(self) -> None:
        assert self.conta._saldo == 0