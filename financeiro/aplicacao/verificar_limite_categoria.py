from financeiro.dominio.categoria import Categoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.repositorio_lancamento import RepositorioLancamento


class VerificarLimiteCategoria:
    def __init__(self, repo_lancamento: RepositorioLancamento) -> None:
        self._repo_lancamento = repo_lancamento

    def executar(self, categoria: Categoria) -> bool:
        if not isinstance(categoria, CategoriaDespesa):
            raise ValueError("Essa categoria não possui gasto máximo")

        total_gasto = -sum(
            i.valor
            for i in self._repo_lancamento.listar()
            if not i.fechado and i.categoria == categoria
        )
        return categoria.gasto_max < total_gasto
