from financeiro.infraestrutura.importadores import ImportadorBancoItau
from financeiro.dominio.formato_extrato import ExtratoBrutoDTO
from financeiro.infraestrutura.leitor_arquivo import LeitorArquivo
from financeiro.dominio.extrato import Extrato


class TestImportadorBanco:

    def setup_method(self):
        self.leitor_arquivo = LeitorArquivo()
        self.importador_itau = ImportadorBancoItau(leitor=self.leitor_arquivo)

    def test_importador_itau_importa_dto(self):
        dto = self.importador_itau.importar_dto(caminho_arquivo="arquivo")
        assert isinstance(dto, ExtratoBrutoDTO)
        assert dto.transacoes[0].categoria == "PIX Recebido"
        assert dto.transacoes[0].data == "2026-10-01"
        assert dto.transacoes[0].valor == 5000.00


    def test_importador_itau_importar(self):
        extrato = self.importador_itau.importar(caminho_arquivo="arquivo")
        assert isinstance(extrato, Extrato)
        assert extrato.data_inicio == "2026-10-01"
        assert extrato.data_fim == "2026-10-31"
        assert len(extrato.fechamentos_filtrados) == 1