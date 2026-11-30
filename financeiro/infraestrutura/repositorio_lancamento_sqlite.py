import sqlite3
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.receita import Receita
from financeiro.dominio.repositorio_lancamento import (
    LancamentoNaoEncontradoError,
    RepositorioLancamento,
)


class RepositorioLancamentoSQLite(RepositorioLancamento):

    def __init__(self, conexao: sqlite3.Connection) -> None:
        self._conexao = conexao

    def adicionar(self, lancamento: Lancamento) -> None:
        tipo = "DESPESA" if isinstance(lancamento, Despesa) else "RECEITA"
        gasto_max = (
            lancamento.categoria.gasto_max
            if isinstance(lancamento.categoria, CategoriaDespesa)
            else None
        )

        with self._conexao:
            cursor = self._conexao.execute(
                "INSERT INTO lancamento "
                "(tipo, categoria_nome, categoria_gasto_max, valor, data, fechado) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    tipo,
                    lancamento.categoria.nome,
                    gasto_max,
                    lancamento.valor,
                    str(lancamento.data),
                    int(lancamento.fechado),
                ),
            )
        lancamento.atribuir_id(cursor.lastrowid)

    def obter(self, id: int) -> Lancamento:
        linha = self._conexao.execute(
            "SELECT id, tipo, categoria_nome, categoria_gasto_max, "
            "valor, data, fechado FROM lancamento WHERE id = ?",
            (id,),
        ).fetchone()
        if linha is None:
            raise LancamentoNaoEncontradoError(f"Lancamento {id} nao encontrado")
        return self._reconstituir(linha)

    def listar(self) -> list[Lancamento]:
        linhas = self._conexao.execute(
            "SELECT id, tipo, categoria_nome, categoria_gasto_max, "
            "valor, data, fechado FROM lancamento"
        ).fetchall()
        return [self._reconstituir(linha) for linha in linhas]

    def atualizar(self, lancamento: Lancamento) -> None:
        with self._conexao:
            cursor = self._conexao.execute(
                "UPDATE lancamento SET categoria_nome = ?, valor = ?, "
                "data = ?, fechado = ? WHERE id = ?",
                (
                    lancamento.categoria.nome,
                    lancamento.valor,
                    str(lancamento.data),
                    int(lancamento.fechado),
                    lancamento.id,
                ),
            )
        if cursor.rowcount == 0:
            raise LancamentoNaoEncontradoError(
                f"Lancamento {lancamento.id} nao encontrado"
            )

    def _reconstituir(self, linha: tuple) -> Lancamento:
        id_lanc, tipo, cat_nome, gasto_max, valor, data, fechado = linha

        if tipo == "DESPESA":
            categoria = CategoriaDespesa(
                nome=cat_nome,
                gasto_max=gasto_max or 0.0,
            )
            lancamento: Lancamento = Despesa(
                categoria=categoria, valor=abs(valor), data=data
            )
        else:
            categoria = CategoriaReceita(nome=cat_nome)
            lancamento = Receita(
                categoria=categoria, valor=valor, data=data
            )

        lancamento.atribuir_id(id_lanc)
        lancamento.fechado = bool(fechado)
        return lancamento