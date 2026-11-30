import sqlite3
from financeiro.dominio.conta import Conta
from financeiro.dominio.repositorio_conta import (
    ContaNaoEncontradaError,
    RepositorioConta,
)


class RepositorioContaSQLite(RepositorioConta):

    def __init__(self, conexao: sqlite3.Connection) -> None:
        self._conexao = conexao

    def adicionar(self, conta: Conta) -> None:
        with self._conexao:
            cursor = self._conexao.execute(
                "INSERT INTO conta (saldo) VALUES (?)",
                (conta.saldo,),
            )
        conta.atribuir_id(cursor.lastrowid)

    def obter(self, id_conta: int) -> Conta:
        linha = self._conexao.execute(
            "SELECT id, saldo FROM conta WHERE id = ?",
            (id_conta,),
        ).fetchone()
        if linha is None:
            raise ContaNaoEncontradaError(f"Conta {id_conta} nao encontrada")
        return self._reconstituir(linha)

    def listar(self) -> list[Conta]:
        linhas = self._conexao.execute(
            "SELECT id, saldo FROM conta"
        ).fetchall()
        return [self._reconstituir(linha) for linha in linhas]

    def atualizar(self, conta: Conta) -> None:
        with self._conexao:
            cursor = self._conexao.execute(
                "UPDATE conta SET saldo = ? WHERE id = ?",
                (conta.saldo, conta.id),
            )
        if cursor.rowcount == 0:
            raise ContaNaoEncontradaError(f"Conta {conta.id} nao encontrada")

    def _reconstituir(self, linha: tuple) -> Conta:
        id_conta, saldo = linha
        conta = Conta()
        conta.atribuir_id(id_conta)
        conta.atualizar_saldo(saldo)
        return conta