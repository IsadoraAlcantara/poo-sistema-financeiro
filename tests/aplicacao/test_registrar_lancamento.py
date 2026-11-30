import pytest
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)
from financeiro.aplicacao.observador_lancamento import ObservadorDeLancamento
from financeiro.dominio.lancamento import Lancamento
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.aplicacao.alerta_meta_estourada import AlertaMetaEstourada

class ObservadorQueFalha(ObservadorDeLancamento):
    def atualizar(self, lancamento: Lancamento) -> None:
        raise RuntimeError("Falha ao enviar notificação")


class TestRegistrarLancamento:

    def setup_method(self) -> None:
        self.cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)
        self.repo_lancamento = RepositorioLancamentoMemoria()
        self.repo_conta = RepositorioContaMemoria()

        self.caso_de_uso = RegistrarLancamento(
            repo_lancamento=self.repo_lancamento,
            repo_conta=self.repo_conta,
        )

        self.conta = Conta()
        self.repo_conta.adicionar(self.conta)

    def test_registra_lancamento_e_atualiza_saldo(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 400, "2026-08-20")
        self.caso_de_uso.executar(id_conta=self.conta.id, lancamento=d1)

        assert len(self.repo_lancamento.listar()) == 1
        assert self.conta.saldo == -400

    def test_registra_lancamento_em_conta_inexistente_falha(self) -> None:
        d1 = Despesa(self.cat_alimentacao, 100, "2026-08-20")
        with pytest.raises(ContaNaoEncontradaError):
            self.caso_de_uso.executar(id_conta=999, lancamento=d1)

    def test_alerta_meta_estourada_como_observador(self) -> None:
        repo_lancamento = RepositorioLancamentoMemoria()
        repo_conta = RepositorioContaMemoria()
        conta = Conta()
        repo_conta.adicionar(conta)

        verificar_limite = VerificarLimiteCategoria(repo_lancamento)
        alerta = AlertaMetaEstourada(verificar_limite)

        registrar = RegistrarLancamento(repo_lancamento, repo_conta)
        registrar.adicionar_observador(alerta)

        cat_lazer = CategoriaDespesa(nome="LAZER", gasto_max=300)
        registrar.executar(conta.id, Despesa(cat_lazer, 200, "2026-11-20"))
        assert len(alerta.alertas_emitidos) == 0

        registrar.executar(conta.id, Despesa(cat_lazer, 150, "2026-11-21"))
        assert len(alerta.alertas_emitidos) == 1
        assert "LAZER" in alerta.alertas_emitidos[0]

    def test_lancamento_permanece_registrado_quando_observador_falha(self) -> None:
        repo_lancamento = RepositorioLancamentoMemoria()
        repo_conta = RepositorioContaMemoria()
        conta = Conta()
        repo_conta.adicionar(conta)

        registrar = RegistrarLancamento(repo_lancamento, repo_conta)
        registrar.adicionar_observador(ObservadorQueFalha())

        cat_lazer = CategoriaDespesa(nome="LAZER", gasto_max=300)
        despesa = Despesa(cat_lazer, 100, "2026-11-20")

        try:
            registrar.executar(conta.id, despesa)
        except RuntimeError:
            pass

        assert len(repo_lancamento.listar()) == 1
        assert repo_conta.obter(conta.id).saldo == -100