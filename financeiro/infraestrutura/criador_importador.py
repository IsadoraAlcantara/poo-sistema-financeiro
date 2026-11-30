from financeiro.dominio.criador_importador import (
    CriadorImportador,
    OpcoesBanco,
)
from financeiro.dominio.importador_banco import ImportadorBanco
from financeiro.dominio.leitor import Leitor
from financeiro.infraestrutura.importadores import (
    ImportadorBancoInter,
    ImportadorBancoItau,
)


class CriadorImportadorBancos(CriadorImportador):
    def __init__(self, leitor: Leitor) -> None:
        self._leitor = leitor

    def criar(self, banco: OpcoesBanco) -> ImportadorBanco:
        if banco == OpcoesBanco.INTER:
            return ImportadorBancoInter(leitor=self._leitor)
        if banco == OpcoesBanco.ITAU:
            return ImportadorBancoItau(leitor=self._leitor)
        raise ValueError(f"Banco desconhecido: {banco}")