from financeiro.infraestrutura.documentos import (
    DocumentoCSV,
    DocumentoHTML,
    DocumentoPDF,
)
from financeiro.infraestrutura.exportadores import (
    ExportadorCSV,
    ExportadorHTML,
    ExportadorPDF,
)


class TestExportadores:

    def test_exportador_pdf_cria_documento_pdf(self) -> None:
        exportador = ExportadorPDF()
        documento = exportador.criar_documento()
        assert isinstance(documento, DocumentoPDF)

    def test_exportador_csv_cria_documento_csv(self) -> None:
        exportador = ExportadorCSV()
        documento = exportador.criar_documento()
        assert isinstance(documento, DocumentoCSV)

    def test_exportador_html_cria_documento_html(self) -> None:
        exportador = ExportadorHTML()
        documento = exportador.criar_documento()
        assert isinstance(documento, DocumentoHTML)
