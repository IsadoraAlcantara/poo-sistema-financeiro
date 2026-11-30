import sqlite3

ESQUEMA = """
CREATE TABLE IF NOT EXISTS conta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    saldo REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS lancamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,
    categoria_nome TEXT NOT NULL,
    categoria_gasto_max REAL,
    valor REAL NOT NULL,
    data TEXT NOT NULL,
    fechado INTEGER NOT NULL DEFAULT 0
);
"""


def criar_esquema(conexao: sqlite3.Connection) -> None:
    conexao.executescript(ESQUEMA)