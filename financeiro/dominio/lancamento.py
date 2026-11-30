from financeiro.dominio.categoria import Categoria


class Lancamento:

    def __init__(self, categoria: Categoria, valor: int, data: str) -> None:
        self.categoria = categoria
        self.valor = valor
        self.data = data
        self._id: int | None = None
        self.fechado = False

    @property
    def id(self) -> int | None:
        return self._id

    def atribuir_id(self, id: int) -> None:
        if self._id is not None:
            raise ValueError("O lançamento já possui identidade")
        self._id = id

    def alterar_valor(self, novo_valor) -> None:
        if novo_valor <= 0:
            raise ValueError("O valor de um lançamento não pode ser zero ou negativo")
        self.valor = novo_valor

    def alterar_categoria(self, nova_categoria: Categoria) -> None:
        self.categoria = nova_categoria