from collections.abc import Callable
from financeiro.composicao import Aplicacao
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita


def executar_cenario(app: Aplicacao) -> None:
    print("=== INICIANDO CENÁRIO DE DEMONSTRAÇÃO ===\n")

    # 1. Criação da conta
    conta = Conta()
    app.gerenciar_conta.criar(conta)
    print(
        f"[Conta] Conta criada com ID: {conta.id} | Saldo inicial: R$ {conta.saldo:.2f}"
    )

    # 2. Definição de categorias fixas (incluindo uma meta de limite para estourar)
    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_freelance = CategoriaReceita(nome="FREELANCE")
    cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500.00)
    cat_lazer = CategoriaDespesa(nome="LAZER", gasto_max=200.00)

    print("\n[Categorias] Categorias configuradas:")
    print(f" - Receitas: {cat_salario.nome}, {cat_freelance.nome}")
    print(
        f" - Despesas: {cat_alimentacao.nome} (Meta: R$ {cat_alimentacao.gasto_max:.2f}), "
        f"{cat_lazer.nome} (Meta: R$ {cat_lazer.gasto_max:.2f})"
    )

    # 3. Registro de receitas
    print("\n[Lançamentos] Registrando receitas...")
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_salario, 3500.00, "2026-11-05"),
    )
    print(" + Receita de R$ 3500.00 (SALARIO) registrada.")

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_freelance, 650.00, "2026-11-12"),
    )
    print(" + Receita de R$ 650.00 (FREELANCE) registrada.")

    # 4. Registro de despesas (fazendo a categoria ALIMENTACAO estourar a meta de R$ 500)
    print("\n[Lançamentos] Registrando despesas...")
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_lazer, 120.00, "2026-11-15"),
    )
    print(" - Despesa de R$ 120.00 (LAZER) registrada.")

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_alimentacao, 320.00, "2026-11-18"),
    )
    print(" - Despesa de R$ 320.00 (ALIMENTACAO) registrada.")

    print(
        " - Registrando nova despesa de R$ 250.00 em ALIMENTACAO (vai estourar a meta)..."
    )
    # Aqui o barramento deve disparar AlertarMetaEstourada automaticamente
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_alimentacao, 250.00, "2026-11-22"),
    )

    # 5. Verificação de metas e fechamento de período
    print("\n[Status das Metas]")
    estourou_alimentacao = app.verificar_limite_categoria.executar(cat_alimentacao)
    estourou_lazer = app.verificar_limite_categoria.executar(cat_lazer)
    print(
        f" - Meta {cat_alimentacao.nome} estourada? {'Sim' if estourou_alimentacao else 'Não'}"
    )
    print(f" - Meta {cat_lazer.nome} estourada? {'Sim' if estourou_lazer else 'Não'}")

    fechamento = app.fechar_periodo.executar(id_conta=conta.id, periodo="2026-11")
    conta_atualizada = app.gerenciar_conta.obter(conta.id)

    print("\n[Fechamento 2026-11]")
    print(
        f" - Saldo consolidado no fechamento: R$ {fechamento.saldo_final_consolidado:.2f}"
    )
    print(f" - Saldo atual na conta: R$ {conta_atualizada.saldo:.2f}")
    print("\n=== FIM DO CENÁRIO ===")


def cenario_meta_estourada(
    app: Aplicacao, saida: Callable[[str], None] = print
) -> None:
    saida("=== CENÁRIO: FLUXO COMPLETO E META ESTOURADA ===")

    conta = Conta()
    app.gerenciar_conta.criar(conta)
    saida(f"Conta criada: {conta.id}")

    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_alimentacao = CategoriaDespesa(nome="ALIMENTACAO", gasto_max=500)

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_salario, 3000.0, "2026-11-05"),
    )
    saida("Receita registrada: R$ 3000.00 (SALARIO)")

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_alimentacao, 320.0, "2026-11-10"),
    )
    saida("Despesa registrada: R$ 320.00 (ALIMENTACAO)")

    # Este lançamento ultrapassa o limite de 500 e dispara o evento no barramento
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_alimentacao, 250.0, "2026-11-15"),
    )
    saida("Despesa registrada: R$ 250.00 (ALIMENTACAO) -> Meta estourada!")

    estourou = app.verificar_limite_categoria.executar(cat_alimentacao)
    saida(f"Limite ALIMENTACAO estourado? {estourou}")

    fechamento = app.fechar_periodo.executar(id_conta=conta.id, periodo="2026-11")
    saida(
        f"Fechamento 2026-11 | Saldo consolidado: R$ {fechamento.saldo_final_consolidado:.2f}"
    )


def cenario_dentro_do_limite(
    app: Aplicacao, saida: Callable[[str], None] = print
) -> None:
    saida("=== CENÁRIO: GASTOS DENTRO DO LIMITE ===")

    conta = Conta()
    app.gerenciar_conta.criar(conta)

    cat_salario = CategoriaReceita(nome="SALARIO")
    cat_lazer = CategoriaDespesa(nome="LAZER", gasto_max=400)

    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Receita(cat_salario, 2500.0, "2026-11-05"),
    )
    app.registrar_lancamento.executar(
        id_conta=conta.id,
        lancamento=Despesa(cat_lazer, 150.0, "2026-11-12"),
    )

    estourou = app.verificar_limite_categoria.executar(cat_lazer)
    conta_atualizada = app.gerenciar_conta.obter(conta.id)
    saida(
        f"Limite LAZER estourado? {estourou} | Saldo final: R$ {conta_atualizada.saldo:.2f}"
    )


CENARIOS: dict[str, Callable[[Aplicacao, Callable[[str], None]], None]] = {
    "meta_estourada": cenario_meta_estourada,
    "dentro_do_limite": cenario_dentro_do_limite,
}
