from financeiro.aplicacao.exportar_extrato import ExportarExtratoCasoDeUso
from financeiro.dominio.extrato import Extrato
from financeiro.infraestrutura.exportadores import ExportadorPDF


class TestExportarExtrato:

    def test_exporta_extrato_em_pdf(self, capsys) -> None:
        exportador = ExportadorPDF()
        caso_de_uso = ExportarExtratoCasoDeUso(exportador=exportador)

        extrato = Extrato(
            data_inicio="2026-10-01",
            data_fim="2026-10-31",
            fechamentos_totais=[],
        )
        nome_arquivo = "transacoes"
        caso_de_uso.executar(extrato=extrato, nome_arquivo=nome_arquivo)

        saida_console = capsys.readouterr().out
        assert f"[Gerando Arquivo: {nome_arquivo}.pdf]" in saida_console