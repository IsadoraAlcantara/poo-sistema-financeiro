from financeiro.conta import Conta
from financeiro.lancamento import Lancamento
from financeiro.repositorio_lancamento import RepositorioLancamento
from financeiro.categoria import Categoria
from financeiro.categoria_despesa import CategoriaDespesa
from financeiro.fechamento import Fechamento


class ServicoLancamento:
    def __init__(self, repositorio: RepositorioLancamento) -> None:
        self._repositorio = repositorio

    def registrar_lancamento(self, conta: Conta, lancamento: Lancamento) -> None:
        self._repositorio.adicionar(lancamento)
        conta.atualizar_saldo(lancamento)

    def listar_lancamentos_abertos(self) -> list[Lancamento]:
        return [i for i in self._repositorio.listar() if not i.fechado]

    def listar_lancamento_por_categoria(
        self, categoria_escolhida: Categoria
    ) -> list[Lancamento]:
        lancamentos_filtados = [
            i for i in self.listar_lancamentos_abertos() if i.categoria == categoria_escolhida
        ]
        return lancamentos_filtados

    def calcular_total_lancamentos_por_categoria(
        self, categoria_escolhida: Categoria
    ) -> int:
        lancamentos_filtados = self.listar_lancamento_por_categoria(categoria_escolhida)
        return sum(i.valor for i in lancamentos_filtados)

    def excedeu_gasto_max(self, categoria_escolhida) -> bool:
        if not isinstance(categoria_escolhida, CategoriaDespesa):
            raise ValueError("Essa categoria não possui gasto máximo")
        total_gasto = -self.calcular_total_lancamentos_por_categoria(
            categoria_escolhida
        )
        return categoria_escolhida.gasto_max < total_gasto

    def fechar_periodo(self, conta: Conta, periodo: str) -> Fechamento:
        abertos = self.listar_lancamentos_abertos()
        fechamento = conta.fechar_periodo(periodo, abertos)

        for lancamento in abertos:
            lancamento.fechado = True
            self._repositorio.atualizar(lancamento)

        return fechamento


if __name__ == "__main__":
    from financeiro.categoria_despesa import CategoriaDespesa
    from financeiro.categoria_receita import CategoriaReceita
    from financeiro.despesa import Despesa
    from financeiro.receita import Receita
    from financeiro.repositorio_lancamento_memoria import RepositorioLancamentoMemoria

    cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
    cat_salario = CategoriaReceita(nome="SALARIO")

    despesa1 = Despesa(cat_alimentacao, 300, "2026-08-20")
    despesa2 = Despesa(cat_alimentacao, 400, "2026-08-20")
    receita1 = Receita(cat_salario, 1200, "2026-08-21")

    repositorio = RepositorioLancamentoMemoria()
    servico_lancamento = ServicoLancamento(repositorio=repositorio)
    conta = Conta()

    servico_lancamento.registrar_lancamento(conta=conta, lancamento=despesa1)
    servico_lancamento.registrar_lancamento(conta=conta, lancamento=despesa2)
    servico_lancamento.registrar_lancamento(conta=conta, lancamento=receita1)

    listaLancamentos = servico_lancamento.listar_lancamento_por_categoria(cat_alimentacao)

    for l in listaLancamentos:
        print(f"Categoria: {l.categoria.nome}, Valor: {l.valor}, Data: {l.data}")

    print(f"Saldo: {conta.saldo}")
    print(
        f"Valor total por categoria: {servico_lancamento.calcular_total_lancamentos_por_categoria(cat_alimentacao)}"
    )
    print(f"Excedeu o gasto máximo? {servico_lancamento.excedeu_gasto_max(cat_alimentacao)}")

    fechamento_agosto = conta.fechar_periodo("2026-08-01", servico_lancamento.listar_lancamentos_abertos())

    print(f"Receitas: R$ {fechamento_agosto.total_receitas}")
    print(f"Despesas: R$ {fechamento_agosto.total_despesas}")
    print(f"Saldo Final: R$ {fechamento_agosto.saldo_final_consolidado}")