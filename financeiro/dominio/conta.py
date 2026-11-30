from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.lancamento import Lancamento


class Conta:
    def __init__(self) -> None:
        self._id: int | None = None
        self._saldo = 0

    @property
    def id(self) -> int | None:
        return self._id

    def atribuir_id(self, id: int) -> None:
        if self._id is not None:
            raise ValueError("A conta já possui identidade")
        self._id = id

    def atualizar_saldo(self, valor_lacanmento: int) -> None:
        self._saldo += valor_lacanmento

    @property
    def saldo(self):
        return self._saldo

    def fechar_periodo(self, periodo: str, lancamentos_do_periodo: list[Lancamento]) -> Fechamento:
        fechamento = Fechamento(data_fechamento=periodo, lancamentos=lancamentos_do_periodo)
        self.lancamentos = []
        return fechamento


if __name__ == "__main__":
    from financeiro.dominio.categoria_despesa import CategoriaDespesa
    from financeiro.dominio.categoria_receita import CategoriaReceita
    from financeiro.dominio.despesa import Despesa
    from financeiro.dominio.receita import Receita

    cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
    cat_salario = CategoriaReceita(nome="SALARIO")

    despesa1 = Despesa(cat_alimentacao, 300, "2026-08-20")
    receita1 = Receita(cat_salario, 1200, "2026-08-21")
    conta = Conta()

    conta.atualizar_saldo(despesa1.valor)
    conta.atualizar_saldo(receita1.valor)

    print(f"Saldo: {conta.saldo}")

    fechamento_agosto = conta.fechar_periodo(periodo="2026-08-01", lancamentos_do_periodo=[despesa1, receita1])

    print(f"Receitas: R$ {fechamento_agosto.total_receitas}")
    print(f"Despesas: R$ {fechamento_agosto.total_despesas}")
    print(f"Saldo Final: R$ {fechamento_agosto.saldo_final_consolidado}")
