import argparse
from collections.abc import Callable

from financeiro.composicao import montar_aplicacao
from financeiro.entrada.cenario import CENARIOS
from financeiro.entrada.menu import Menu


def main(
    argv: list[str] | None = None,
    entrada: Callable[[str], str] = input,
    saida: Callable[[str], None] = print,
) -> None:
    parser = argparse.ArgumentParser(
        description="Sistema Financeiro: cenários fixos ou menu de terminal."
    )
    parser.add_argument(
        "modo",
        nargs="?",
        choices=["cenario", "menu"],
        default="cenario",
        help="o que executar (padrão: cenario)",
    )
    parser.add_argument("--armazenamento", choices=["memoria", "sqlite"], default="sqlite")
    parser.add_argument("--banco", default=":memory:", help="arquivo SQLite (padrão: memória)")
    parser.add_argument("--cenario", choices=[*CENARIOS, "todos"], default="todos")
    args = parser.parse_args(argv)

    if args.modo == "menu":
        app = montar_aplicacao(armazenamento=args.armazenamento, caminho_banco=args.banco)
        Menu(app, entrada, saida).executar()
        return

    nomes = list(CENARIOS) if args.cenario == "todos" else [args.cenario]
    for nome in nomes:
        # Cada cenário recebe um sistema novo, montado do zero.
        app = montar_aplicacao(armazenamento=args.armazenamento, caminho_banco=args.banco)
        CENARIOS[nome](app, saida)
        saida("")


if __name__ == "__main__":
    main()