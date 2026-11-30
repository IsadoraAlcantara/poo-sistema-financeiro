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
from financeiro.infraestrutura.criador_importador import CriadorImportador
from financeiro.infraestrutura.esquema_sqlite import criar_esquema
from financeiro.infraestrutura.exportadores import ExportadorPDF
from financeiro.infraestrutura.leitor import Leitor
from financeiro.infraestrutura.repositorio_conta_sqlite import RepositorioContaSQLite
from financeiro.infraestrutura.repositorio_lancamento_sqlite import (
    RepositorioLancamentoSQLite,
)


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
    caminho_banco: str = ":memory:",
    exportador: ExportadorExtrato | None = None,
) -> Aplicacao:
    """Raiz de composição: o único lugar que conhece as três camadas."""
    conexao = sqlite3.connect(caminho_banco)
    criar_esquema(conexao)

    # Infraestrutura
    repositorio_conta = RepositorioContaSQLite(conexao)
    repositorio_lancamento = RepositorioLancamentoSQLite(conexao)
    criador_importador = CriadorImportador(leitor=Leitor())
    exportador_selecionado = exportador or ExportadorPDF()

    # Aplicação (casos de uso)
    registrar_lancamento = RegistrarLancamento(
        repo_lancamento=repositorio_lancamento,
        repo_conta=repositorio_conta,
    )

    return Aplicacao(
        gerenciar_conta=GerenciarConta(repositorio_conta),
        registrar_lancamento=registrar_lancamento,
        consultar_lancamentos=ConsultarLancamentos(repositorio_lancamento),
        verificar_limite_categoria=VerificarLimiteCategoria(repositorio_lancamento),
        fechar_periodo=FecharPeriodo(repositorio_conta, repositorio_lancamento),
        importar_extrato=ImportarExtrato(criador_importador, registrar_lancamento),
        exportar_extrato=ExportarExtratoCasoDeUso(exportador_selecionado),
    )


if __name__ == "__main__":
    from financeiro.composicao import montar_aplicacao
    from financeiro.dominio.categoria_despesa import CategoriaDespesa
    from financeiro.dominio.conta import Conta
    from financeiro.dominio.despesa import Despesa

    app = montar_aplicacao("financeiro.db")  # ou montar_aplicacao() para ":memory:"

    conta = Conta()
    app.gerenciar_conta.criar(conta)

    cat_mercado = CategoriaDespesa(nome="MERCADO", gasto_max=800)
    despesa = Despesa(categoria=cat_mercado, valor=250, data="2026-11-30")

    app.registrar_lancamento.executar(id_conta=conta.id, lancamento=despesa)
    print(app.gerenciar_conta.obter(conta.id).saldo)  # -250
