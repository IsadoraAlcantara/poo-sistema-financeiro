import pytest

from financeiro.composicao import Aplicacao, montar_aplicacao
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita
from financeiro.entrada.cenario import CENARIOS
from financeiro.entrada.menu import Menu
from financeiro.main import main


class Roteiro:
    """Uma sessão de terminal escrita de antemão: cada chamada devolve a próxima resposta."""

    def __init__(self, *respostas: str) -> None:
        self._respostas = iter([*respostas, "0"])

    def __call__(self, pergunta: str) -> str:
        return next(self._respostas)


def _rodar(app: Aplicacao, *respostas: str) -> list[str]:
    linhas: list[str] = []
    Menu(app, entrada=Roteiro(*respostas), saida=linhas.append).executar()
    return linhas


@pytest.fixture
def app() -> Aplicacao:
    return montar_aplicacao(armazenamento="memoria")


def preparar_lancamentos(app: Aplicacao) -> str:
    conta = Conta()
    app.gerenciar_conta.criar(conta)
    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_mercado = CategoriaDespesa(nome="MERCADO", gasto_max=600)

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_salario, 3000.0, "2026-11-05"),
    )
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_mercado, 200.0, "2026-11-10"),
    )
    return conta.id


def test_fluxo_completo_pelo_menu(app: Aplicacao) -> None:
    id_conta = str(preparar_lancamentos(app))

    linhas = _rodar(
        app,
        "3", "D", "LAZER", "300",               
        "5", id_conta, "LAZER", "150", "2026-11-15",  
        "7", "LAZER",                           
        "2", id_conta,                          
        "8", id_conta, "2026-11",               
    )

    assert "Categoria 'LAZER' cadastrada na sessão." in linhas
    assert "Lançamento registrado com sucesso." in linhas
    assert "Categoria 'LAZER' (Limite: 300) -> Dentro do limite" in linhas
    assert f"Conta: {id_conta} | Saldo atual: R$ 2650.00" in linhas
    assert "Período 2026-11 fechado | Saldo consolidado: R$ 2650.00" in linhas


def test_menu_traduz_excecoes_sem_quebrar(app: Aplicacao) -> None:
    linhas = _rodar(
        app,
        "2", "2",               
        "3", "D", "INVALIDA", "-50",            
    )

    assert any("[Erro na operação]" in linha for linha in linhas)
    assert any("[Dados inválidos]" in linha for linha in linhas)
    assert linhas[-1] == "Até logo."


def test_execucao_via_main_cenarios() -> None:
    saidas: list[str] = []
    main(["cenario", "--armazenamento", "memoria"], saida=saidas.append)

    texto_completo = "\n".join(saidas)
    assert "CENÁRIO: FLUXO COMPLETO E META ESTOURADA" in texto_completo
    assert "Limite ALIMENTACAO estourado? True" in texto_completo