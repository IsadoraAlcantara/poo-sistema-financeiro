import pytest

from financeiro.aplicacao.manipuladores.alertar_meta_estourada import (
    AlertarMetaEstourada,
)
from financeiro.aplicacao.manipuladores.registrar_auditoria import RegistrarAuditoria
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.eventos import LancamentoRegistrado, MetaAtingida
from financeiro.dominio.receita import Receita
from financeiro.dominio.repositorio_conta import ContaNaoEncontradaError
from financeiro.infraestrutura.barramento_em_memoria import BarramentoEmMemoria
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)


class TestRegistrarLancamento:

    def setup_method(self) -> None:
        self.repo_lancamento = RepositorioLancamentoMemoria()
        self.repo_conta = RepositorioContaMemoria()
        self.barramento = BarramentoEmMemoria()

        self.registrar_lancamento = RegistrarLancamento(
            repo_lancamento=self.repo_lancamento,
            repo_conta=self.repo_conta,
            barramento=self.barramento,
        )

        self.conta = Conta()
        self.repo_conta.adicionar(self.conta)

        self.cat_salario = CategoriaReceita(nome="SALARIO")
        self.cat_mercado = CategoriaDespesa(nome="MERCADO", gasto_max=500)

    def test_registra_receita_e_atualiza_saldo(self) -> None:
        receita = Receita(self.cat_salario, 2500, "2026-11-10")
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=receita)

        assert len(self.repo_lancamento.listar()) == 1
        assert self.repo_conta.obter(self.conta.id).saldo == 2500

    def test_registra_despesa_e_atualiza_saldo(self) -> None:
        despesa = Despesa(self.cat_mercado, 200, "2026-11-12")
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=despesa)

        assert len(self.repo_lancamento.listar()) == 1
        assert self.repo_conta.obter(self.conta.id).saldo == -200

    def test_conta_inexistente_lanca_erro(self) -> None:
        despesa = Despesa(self.cat_mercado, 100, "2026-11-12")
        with pytest.raises(ContaNaoEncontradaError):
            self.registrar_lancamento.executar(id_conta=999, lancamento=despesa)

    def test_publica_evento_lancamento_registrado(self) -> None:
        eventos_capturados: list[LancamentoRegistrado] = []
        self.barramento.inscrever(LancamentoRegistrado, eventos_capturados.append)

        despesa = Despesa(self.cat_mercado, 150, "2026-11-15")
        self.registrar_lancamento.executar(id_conta=self.conta.id, lancamento=despesa)

        assert len(eventos_capturados) == 1
        assert eventos_capturados[0].id_conta == self.conta.id
        assert eventos_capturados[0].lancamento == despesa

    def test_manipuladores_reagem_ao_lancamento_registrado(self) -> None:
        verificar_limite = VerificarLimiteCategoria(self.repo_lancamento)
        alerta_meta = AlertarMetaEstourada(verificar_limite, barramento=self.barramento)
        auditoria = RegistrarAuditoria()

        metas_atingidas: list[MetaAtingida] = []
        self.barramento.inscrever(LancamentoRegistrado, alerta_meta)
        self.barramento.inscrever(LancamentoRegistrado, auditoria)
        self.barramento.inscrever(MetaAtingida, metas_atingidas.append)

        self.registrar_lancamento.executar(
            id_conta=self.conta.id,
            lancamento=Despesa(self.cat_mercado, 300, "2026-11-15"),
        )
        assert len(metas_atingidas) == 0
        assert len(auditoria.registros) == 1

        self.registrar_lancamento.executar(
            id_conta=self.conta.id,
            lancamento=Despesa(self.cat_mercado, 250, "2026-11-16"),
        )
        assert len(metas_atingidas) == 1
        assert metas_atingidas[0].nome_categoria == "MERCADO"
        assert len(auditoria.registros) == 2
