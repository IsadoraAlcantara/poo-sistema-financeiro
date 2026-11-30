from financeiro.aplicacao.importar_extrato import ImportarExtrato
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.conta import Conta
from financeiro.infraestrutura.criador_importador import (
    CriadorImportador,
    OpcoesBanco,
)
from financeiro.infraestrutura.leitor import Leitor
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)


class TestImportarExtrato:

    def setup_method(self) -> None:
        repo_lancamento = RepositorioLancamentoMemoria()
        repo_conta = RepositorioContaMemoria()

        registrar_lancamento = RegistrarLancamento(
            repo_lancamento=repo_lancamento,
            repo_conta=repo_conta,
        )

        self.conta = Conta()
        repo_conta.adicionar(self.conta)

        leitor = Leitor()
        criador_importador = CriadorImportador(leitor=leitor)

        self.caso_de_uso = ImportarExtrato(
            criador_importador=criador_importador,
            registrar_lancamento=registrar_lancamento,
        )

    def test_importa_novos_lancamentos_e_atualiza_saldo(self) -> None:
        self.caso_de_uso.executar(
            id_conta=self.conta.id,
            caminho_arquivo="extrato_outubro.csv",
            banco=OpcoesBanco.INTER,
        )
        assert self.conta.saldo == 4550.00