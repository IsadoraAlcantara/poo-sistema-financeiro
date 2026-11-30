import pytest
from financeiro.composicao import Aplicacao, montar_aplicacao
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita


@pytest.fixture(params=["memoria", "sqlite"])
def app(request) -> Aplicacao:
    return montar_aplicacao(armazenamento=request.param)


def test_fluxo_completo_nos_dois_armazenamentos(app: Aplicacao) -> None:
    conta = Conta()
    app.gerenciar_conta.criar(conta)

    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_mercado = CategoriaDespesa(nome="MERCADO", gasto_max=600)

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_salario, 3000, "2026-11-05"),
    )
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_mercado, 450, "2026-11-10"),
    )

    assert app.verificar_limite_categoria.executar(cat_mercado) is False

    fechamento = app.fechar_periodo.executar(id_conta=conta.id, periodo="2026-11")
    assert fechamento.saldo_final_consolidado == 2550
    assert app.gerenciar_conta.obter(conta.id).saldo == 2550


def test_armazenamento_desconhecido_lanca_erro() -> None:
    with pytest.raises(ValueError, match="Armazenamento desconhecido"):
        montar_aplicacao(armazenamento="oracle")