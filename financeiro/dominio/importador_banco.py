from abc import ABC, abstractmethod

from financeiro.dominio.extrato import Extrato
from financeiro.dominio.formato_extrato import ExtratoBrutoDTO
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.leitor import Leitor, OpcoesFormatoExtrato

class ImportadorBanco(ABC):

    def __init__(self, leitor: Leitor) -> None:
        self.leitor = leitor

    @abstractmethod
    def importar_dto(self, caminho_arquivo: str) -> ExtratoBrutoDTO:
        pass

    def importar(self, caminho_arquivo: str) -> Extrato:
        dto = self.importar_dto(caminho_arquivo)
        return self._converter_dto_para_extrato(dto=dto)

    def _converter_dto_para_extrato(self, dto: ExtratoBrutoDTO) -> Extrato:
        fechamento_inicial = Fechamento(lancamentos=dto.transacoes, data_fechamento=dto.data_fim)
        return Extrato(
            data_inicio=dto.data_inicio,
            data_fim=dto.data_fim,
            fechamentos_totais=[fechamento_inicial],
        )