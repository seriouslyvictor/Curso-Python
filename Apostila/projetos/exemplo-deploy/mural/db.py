"""Funções que conversam com o SQLite."""
import sqlite3
from pathlib import Path

PASTA = Path(__file__).resolve().parent
BANCO = PASTA / "dados.db"
ESQUEMA = PASTA / "schema.sql"


def conectar():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabelas():
    with conectar() as conexao:
        conexao.executescript(ESQUEMA.read_text(encoding="utf-8"))


def listar():
    criar_tabelas()
    with conectar() as conexao:
        return conexao.execute(
            "SELECT autor, texto, criado_em FROM recados ORDER BY id DESC"
        ).fetchall()


def inserir(autor, texto):
    with conectar() as conexao:
        conexao.execute(
            "INSERT INTO recados (autor, texto) VALUES (?, ?)", (autor, texto)
        )
