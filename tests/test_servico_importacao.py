import pytest
from financeiro.conta import Conta
from financeiro.ServicoImportacao.criador_importador import CriadorImportador
from financeiro.ServicoImportacao.leitor import Leitor
from financeiro.ServicoImportacao.servico_importacao import ServicoImportacao
from financeiro.ServicoImportacao.criador_importador import OpcoesBanco
from financeiro.extrato import Extrato
from financeiro.ServicoImportacao.exportador_extrato import ExportadorPDF
from financeiro.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.repositorio_lancamento_memoria import RepositorioLancamentoMemoria
from financeiro.servico_lancamento import ServicoLancamento


class TestServicoImportacao:

    def setup_method(self):
        repo_lancamento = RepositorioLancamentoMemoria()
        repo_conta = RepositorioContaMemoria()

        self.servico_lancamento = ServicoLancamento(
            repo_lancamento=repo_lancamento, repo_conta=repo_conta
        )

        self.conta = Conta()
        self.conta.atribuir_id(1)

        repo_conta.adicionar(self.conta)

        leitor = Leitor()
        criador_importador = CriadorImportador(leitor=leitor)
        self.servico_importacao = ServicoImportacao(
            criador_importador=criador_importador
        )

    def test_verifica_novos_lancamentos(self):
        self.servico_importacao.importar_para_conta(
            id_conta=1,
            caminho_arquivo="extrato_outubro.csv",
            banco=OpcoesBanco.INTER,
            servico_lancamento=self.servico_lancamento
        )
        assert self.conta.saldo == 4550.00

    def test_exporta_extrato(self, capsys):
        exportador = ExportadorPDF()
        extrato = Extrato(
            data_inicio="2026-10-01", data_fim="2026-10-31", fechamentos_totais=[]
        )
        nome_arquivo = "transacoes"
        self.servico_importacao.exportar_extrato(
            extrato=extrato, nome_arquivo=nome_arquivo, exportador=exportador
        )

        captured = capsys.readouterr()
        saida_console = captured.out

        assert f"[Gerando Arquivo: {nome_arquivo}.pdf]" in saida_console
