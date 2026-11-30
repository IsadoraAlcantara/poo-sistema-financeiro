import pytest
from financeiro.infraestrutura.criador_importador import CriadorImportadorBancos, OpcoesBanco
from financeiro.infraestrutura.importadores import ImportadorBancoInter
from financeiro.infraestrutura.leitor_arquivo import LeitorArquivo


class TestCriadorImportador:

    def setup_method(self) -> None:
        leitor = LeitorArquivo()
        self.criador_importador = CriadorImportadorBancos(leitor=leitor)

    def test_cria_importacao_banco_inter(self) -> None:
        importador = self.criador_importador.criar(banco=OpcoesBanco.INTER)
        assert isinstance(importador, ImportadorBancoInter)

    def test_banco_desconhecido_lanca_erro(self) -> None:
        with pytest.raises(ValueError):
            self.criador_importador.criar(banco="banco qualquer")
            