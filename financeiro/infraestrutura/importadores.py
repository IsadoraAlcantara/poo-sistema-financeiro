from financeiro.dominio.formato_extrato import ExtratoBrutoDTO
from financeiro.dominio.importador_banco import ImportadorBanco
from financeiro.dominio.leitor import OpcoesFormatoExtrato


class ImportadorBancoInter(ImportadorBanco):

    def importar_dto(self, caminho_arquivo: str) -> ExtratoBrutoDTO:
        return self.leitor.ler(
            caminho_arquivo,
            formato=OpcoesFormatoExtrato.CSV,
            delimitador=";",
            coluna_data="data",
            coluna_valor="montante",
        )

class ImportadorBancoItau(ImportadorBanco):

    def importar_dto(self, caminho_arquivo: str) -> ExtratoBrutoDTO:
        return self.leitor.ler(
            caminho_arquivo,
            formato=OpcoesFormatoExtrato.OFX,
            fitid_validacao=True,
        )