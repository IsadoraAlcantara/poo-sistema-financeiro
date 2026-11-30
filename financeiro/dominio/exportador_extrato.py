from abc import ABC, abstractmethod

from financeiro.dominio.extrato import Extrato
from financeiro.dominio.documento import (
    Documento,
)

class ExportadorExtrato(ABC):
    def exportar(self, extrato: Extrato, nome_arquivo: str) -> None:
        documento = self.criar_documento()

        titulo = f"EXTRATO CONSOLIDADO ({extrato.data_inicio} até {extrato.data_fim})"
        documento.adicionar_cabecalho(titulo)

        lancamentos = [
            f"Fechamentos inclusos : {len(extrato.fechamentos_filtrados)}",
            f"Total de lançamentos : {extrato.total_lancamentos}",
            f"Total de Créditos     : R$ {extrato.total_receitas:.2f}",
            f"Total de Débitos      : R$ {extrato.total_despesas:.2f}",
        ]
        documento.adicionar_corpo(lancamentos)

        rodape = (
            f"Saldo Consolidado: R$ {extrato.saldo_final:.2f} | "
            f"Conciliação Pendente: {'Sim' if extrato.possui_conciliacao_pendente() else 'Não'}"
        )
        documento.adicionar_rodape(rodape)
        documento.salvar(nome_arquivo)

    @abstractmethod
    def criar_documento(self) -> Documento:
        pass
