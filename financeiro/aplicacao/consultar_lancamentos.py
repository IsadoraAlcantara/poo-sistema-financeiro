from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.repositorio_lancamento import RepositorioLancamento


class ConsultarLancamentos:
    def __init__(self, repo_lancamento: RepositorioLancamento) -> None:
        self._repo_lancamento = repo_lancamento

    def listar_abertos(self) -> list[Lancamento]:
        return [i for i in self._repo_lancamento.listar() if not i.fechado]

    def listar_por_categoria(self, categoria: Categoria) -> list[Lancamento]:
        return [
            i
            for i in self.listar_abertos()
            if i.categoria == categoria
        ]

    def calcular_total_por_categoria(self, categoria: Categoria) -> float:
        lancamentos = self.listar_por_categoria(categoria)
        return sum(i.valor for i in lancamentos)