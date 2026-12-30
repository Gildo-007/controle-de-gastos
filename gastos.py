"""Controle de gastos no terminal, com SQLite."""
import sqlite3
from decimal import Decimal, InvalidOperation


def conectar(caminho="gastos.db"):
    con = sqlite3.connect(caminho)
    con.execute("""CREATE TABLE IF NOT EXISTS gastos (
        id INTEGER PRIMARY KEY,
        descricao TEXT NOT NULL,
        categoria TEXT NOT NULL,
        centavos INTEGER NOT NULL CHECK (centavos > 0))""")
    return con


def para_centavos(texto):
    try:
        valor = Decimal(texto.strip().replace(",", "."))
        centavos = int((valor * 100).to_integral_value())
    except (InvalidOperation, ValueError, OverflowError):
        raise ValueError("valor inválido")
    if centavos <= 0:
        raise ValueError("o valor deve ser positivo")
    return centavos


def adicionar(con, descricao, categoria, valor):
    with con:
        con.execute("INSERT INTO gastos (descricao, categoria, centavos) VALUES (?, ?, ?)",
                    (descricao.strip(), categoria.strip().lower(), para_centavos(valor)))


def totais(con):
    return con.execute("SELECT categoria, SUM(centavos) FROM gastos "
                       "GROUP BY categoria ORDER BY 2 DESC").fetchall()


def main():
    con = conectar()
    while True:
        opcao = input("\n1) Adicionar  2) Totais  0) Sair: ").strip()
        if opcao == "1":
            try:
                adicionar(con, input("Descrição: "), input("Categoria: "), input("Valor: "))
                print("Salvo!")
            except ValueError as erro:
                print("Erro:", erro)
        elif opcao == "2":
            for categoria, centavos in totais(con):
                print(f"{categoria}: R$ {centavos / 100:.2f}")
        elif opcao == "0":
            break
    con.close()


if __name__ == "__main__":
    main()
