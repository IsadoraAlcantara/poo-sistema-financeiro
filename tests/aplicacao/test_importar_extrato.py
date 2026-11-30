from financeiro.aplicacao.importar_extrato import ImportarExtrato
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.conta import Conta
from financeiro.dominio.criador_importador import OpcoesBanco
from financeiro.infraestrutura.criador_importador import CriadorImportadorBancos
from financeiro.infraestrutura.leitor_arquivo import LeitorArquivo
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)
from financeiro.infraestrutura.barramento_em_memoria import BarramentoEmMemoria


class TestImportarExtrato:

    def setup_method(self) -> None:
        repo_lancamento = RepositorioLancamentoMemoria()
        repo_conta = RepositorioContaMemoria()

        barramento = BarramentoEmMemoria()
        self.registrar_lancamento = RegistrarLancamento(
            repo_lancamento=repo_lancamento,
            repo_conta=repo_conta,
            barramento=barramento,
        )

        self.conta = Conta()
        repo_conta.adicionar(self.conta)

        leitor = LeitorArquivo()
        criador_importador = CriadorImportadorBancos(leitor=leitor)

        self.caso_de_uso = ImportarExtrato(
            criador_importador=criador_importador,
            registrar_lancamento=self.registrar_lancamento,
        )

    def test_importa_novos_lancamentos_e_atualiza_saldo(self) -> None:
        self.caso_de_uso.executar(
            id_conta=self.conta.id,
            caminho_arquivo="extrato_outubro.csv",
            banco=OpcoesBanco.INTER,
        )
        assert self.conta.saldo == 4550.00
