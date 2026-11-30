import sqlite3
from dataclasses import dataclass

from financeiro.aplicacao.consultar_lancamentos import ConsultarLancamentos
from financeiro.aplicacao.exportar_extrato import ExportarExtratoCasoDeUso
from financeiro.aplicacao.fechar_periodo import FecharPeriodo
from financeiro.aplicacao.gerenciar_conta import GerenciarConta
from financeiro.aplicacao.importar_extrato import ImportarExtrato
from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.dominio.exportador_extrato import ExportadorExtrato
from financeiro.infraestrutura.criador_importador import CriadorImportadorBancos
from financeiro.infraestrutura.esquema_sqlite import criar_esquema
from financeiro.infraestrutura.exportadores import ExportadorPDF
from financeiro.infraestrutura.leitor_arquivo import LeitorArquivo
from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria
from financeiro.infraestrutura.repositorio_conta_sqlite import RepositorioContaSQLite
from financeiro.infraestrutura.repositorio_lancamento_memoria import (
    RepositorioLancamentoMemoria,
)
from financeiro.infraestrutura.repositorio_lancamento_sqlite import (
    RepositorioLancamentoSQLite,
)
from financeiro.infraestrutura.barramento_em_memoria import BarramentoEmMemoria
from financeiro.dominio.eventos import LancamentoRegistrado
from financeiro.aplicacao.manipuladores.alertar_meta_estourada import AlertarMetaEstourada
from financeiro.aplicacao.manipuladores.registrar_auditoria import RegistrarAuditoria


@dataclass
class Aplicacao:
    gerenciar_conta: GerenciarConta
    registrar_lancamento: RegistrarLancamento
    consultar_lancamentos: ConsultarLancamentos
    verificar_limite_categoria: VerificarLimiteCategoria
    fechar_periodo: FecharPeriodo
    importar_extrato: ImportarExtrato
    exportar_extrato: ExportarExtratoCasoDeUso


def montar_aplicacao(
    armazenamento: str = "sqlite",
    caminho_banco: str = ":memory:",
    exportador: ExportadorExtrato | None = None,
) -> Aplicacao:
    if armazenamento == "memoria":
        repositorio_conta = RepositorioContaMemoria()
        repositorio_lancamento = RepositorioLancamentoMemoria()
    elif armazenamento == "sqlite":
        conexao = sqlite3.connect(caminho_banco)
        criar_esquema(conexao)
        repositorio_conta = RepositorioContaSQLite(conexao)
        repositorio_lancamento = RepositorioLancamentoSQLite(conexao)
    else:
        raise ValueError(f"Armazenamento desconhecido: {armazenamento}")

    criador_importador = CriadorImportadorBancos(leitor=LeitorArquivo())
    exportador_selecionado = exportador or ExportadorPDF()

    barramento = BarramentoEmMemoria()
    verificar_limite = VerificarLimiteCategoria(repositorio_lancamento)

    alerta_meta = AlertarMetaEstourada(verificar_limite, barramento=barramento)
    auditoria = RegistrarAuditoria()

    barramento.inscrever(LancamentoRegistrado, alerta_meta)
    barramento.inscrever(LancamentoRegistrado, auditoria)

    registrar_lancamento = RegistrarLancamento(
        repo_lancamento=repositorio_lancamento,
        repo_conta=repositorio_conta,
        barramento=barramento,
    )

    return Aplicacao(
        gerenciar_conta=GerenciarConta(repositorio_conta),
        registrar_lancamento=registrar_lancamento,
        consultar_lancamentos=ConsultarLancamentos(repositorio_lancamento),
        verificar_limite_categoria=verificar_limite,
        fechar_periodo=FecharPeriodo(repositorio_conta, repositorio_lancamento),
        importar_extrato=ImportarExtrato(criador_importador, registrar_lancamento),
        exportar_extrato=ExportarExtratoCasoDeUso(exportador_selecionado),
    )