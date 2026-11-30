from financeiro.dominio.documento import Documento
from financeiro.dominio.exportador_extrato import ExportadorExtrato
from financeiro.infraestrutura.documentos import (
    DocumentoCSV,
    DocumentoHTML,
    DocumentoPDF,
)


class ExportadorPDF(ExportadorExtrato):
    def criar_documento(self) -> Documento:
        return DocumentoPDF()


class ExportadorCSV(ExportadorExtrato):
    def criar_documento(self) -> Documento:
        return DocumentoCSV()


class ExportadorHTML(ExportadorExtrato):
    def criar_documento(self) -> Documento:
        return DocumentoHTML()


if __name__ == "__main__":
    from financeiro.dominio.categoria_despesa import CategoriaDespesa
    from financeiro.dominio.categoria_receita import CategoriaReceita
    from financeiro.dominio.conciliacao import Conciliacao
    from financeiro.dominio.conta import Conta
    from financeiro.dominio.despesa import Despesa
    from financeiro.dominio.extrato import Extrato
    from financeiro.dominio.receita import Receita

    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=1000)

    d2 = Despesa(cat_alimentacao, 600, "2026-11-20")
    r2 = Receita(cat_salario, 1200, "2026-11-21")
    conta = Conta()

    conta.adicionar_lancamento(d2)
    conta.adicionar_lancamento(r2)

    fechamento_novembro = conta.fechar_periodo("2026-11-30")
    todos_fechamentos = [fechamento_novembro]

    gastos_banco = [
        Despesa(cat_alimentacao, 600, "2026-11-03"),
        Receita(cat_salario, 1200, "2026-11-04"),
    ]

    conciliacao_nov = Conciliacao(
        lancamentos_origem=fechamento_novembro.lancamentos,
        lancamentos_destino=gastos_banco,
    )

    extrato_novembro = Extrato(
        data_inicio="2026-11-01",
        data_fim="2026-11-31",
        fechamentos_totais=todos_fechamentos,
        conciliacoes=[conciliacao_nov],
    )

    exportadores: list[ExportadorExtrato] = [
        ExportadorPDF(),
        ExportadorCSV(),
        ExportadorHTML(),
    ]

    for exportador in exportadores:
        exportador.exportar(extrato_novembro, "extrato_novembro_2026")
