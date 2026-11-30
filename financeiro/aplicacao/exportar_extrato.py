from financeiro.dominio.exportador_extrato import ExportadorExtrato
from financeiro.dominio.extrato import Extrato


class ExportarExtratoCasoDeUso:
    def __init__(self, exportador: ExportadorExtrato) -> None:
        self._exportador = exportador

    def executar(self, extrato: Extrato, nome_arquivo: str) -> None:
        self._exportador.exportar(extrato=extrato, nome_arquivo=nome_arquivo)