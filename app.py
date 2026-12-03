
from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date, timedelta

app = Flask(__name__)

# Conectar ao banco de dados
def conectar():
    conexao = sqlite3.connect("banco.db")
    conexao.row_factory = sqlite3.Row
    return conexao


# Criar as tabelas do sistema
def criar_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS imoveis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        endereco TEXT,
        valor REAL,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inquilinos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        telefone TEXT,
        email TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contratos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        imovel TEXT,
        inquilino TEXT,
        inicio TEXT,
        fim TEXT,
        valor REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pagamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inquilino TEXT,
        valor REAL,
        vencimento TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS manutencoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        imovel TEXT,
        descricao TEXT,
        data TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        tipo TEXT,
        vencimento TEXT
    )
    """)

    conexao.commit()
    conexao.close()


# Página inicial
@app.route("/")
def inicio():
    conexao = conectar()

    imoveis = conexao.execute("SELECT * FROM imoveis").fetchall()
    inquilinos = conexao.execute("SELECT * FROM inquilinos").fetchall()
    contratos = conexao.execute("SELECT * FROM contratos").fetchall()
    pagamentos = conexao.execute("SELECT * FROM pagamentos").fetchall()
    manutencoes = conexao.execute("SELECT * FROM manutencoes").fetchall()
    documentos = conexao.execute("SELECT * FROM documentos").fetchall()

    conexao.close()

    # Criar avisos de vencimentos
    avisos = []
    hoje = date.today()

    for contrato in contratos:
        if contrato["fim"]:
            vencimento = date.fromisoformat(contrato["fim"])
            dias = (vencimento - hoje).days

            if 0 <= dias <= 45:
                avisos.append(
                    f"Contrato de {contrato['inquilino']} vence em {dias} dias."
                )

            elif dias < 0:
                avisos.append(
                    f"Contrato de {contrato['inquilino']} está vencido."
                )

    for pagamento in pagamentos:
        if pagamento["vencimento"] and pagamento["status"] != "Pago":
            vencimento = date.fromisoformat(pagamento["vencimento"])
            dias = (vencimento - hoje).days

            if dias == 0:
                avisos.append(
                    f"Aluguel de {pagamento['inquilino']} vence hoje."
                )
            elif dias == 1:
                avisos.append(
                    f"Aluguel de {pagamento['inquilino']} vence amanhã."
                )
            elif dias < 0:
                avisos.append(
                    f"Aluguel de {pagamento['inquilino']} está atrasado."
                )

    for documento in documentos:
        if documento["vencimento"]:
            vencimento = date.fromisoformat(documento["vencimento"])
            dias = (vencimento - hoje).days

            if 0 <= dias <= 12:
                avisos.append(
                    f"{documento['tipo']} de {documento['nome']} vence em {dias} dias."
                )

            elif dias < 0:
                avisos.append(
                    f"{documento['tipo']} de {documento['nome']} está vencido."
                )

    return render_template(
        "index.html",
        imoveis=imoveis,
        inquilinos=inquilinos,
        contratos=contratos,
        pagamentos=pagamentos,
        manutencoes=manutencoes,
        documentos=documentos,
        avisos=avisos
    )


# Cadastrar imóvel
@app.route("/imovel", methods=["POST"])
def cadastrar_imovel():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO imoveis (nome, endereco, valor, status) VALUES (?, ?, ?, ?)",
        (
            request.form["nome"],
            request.form["endereco"],
            request.form["valor"],
            request.form["status"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Cadastrar inquilino
@app.route("/inquilino", methods=["POST"])
def cadastrar_inquilino():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO inquilinos (nome, telefone, email) VALUES (?, ?, ?)",
        (
            request.form["nome"],
            request.form["telefone"],
            request.form["email"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Cadastrar contrato
@app.route("/contrato", methods=["POST"])
def cadastrar_contrato():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO contratos (imovel, inquilino, inicio, fim, valor) VALUES (?, ?, ?, ?, ?)",
        (
            request.form["imovel"],
            request.form["inquilino"],
            request.form["inicio"],
            request.form["fim"],
            request.form["valor"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Cadastrar pagamento
@app.route("/pagamento", methods=["POST"])
def cadastrar_pagamento():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO pagamentos (inquilino, valor, vencimento, status) VALUES (?, ?, ?, ?)",
        (
            request.form["inquilino"],
            request.form["valor"],
            request.form["vencimento"],
            request.form["status"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Cadastrar manutenção
@app.route("/manutencao", methods=["POST"])
def cadastrar_manutencao():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO manutencoes (imovel, descricao, data, status) VALUES (?, ?, ?, ?)",
        (
            request.form["imovel"],
            request.form["descricao"],
            request.form["data"],
            request.form["status"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Cadastrar documento
@app.route("/documento", methods=["POST"])
def cadastrar_documento():
    conexao = conectar()
    conexao.execute(
        "INSERT INTO documentos (nome, tipo, vencimento) VALUES (?, ?, ?)",
        (
            request.form["nome"],
            request.form["tipo"],
            request.form["vencimento"]
        )
    )
    conexao.commit()
    conexao.close()
    return redirect("/")


# Excluir registros
@app.route("/excluir/<tabela>/<int:id>")
def excluir(tabela, id):
    tabelas_permitidas = [
        "imoveis",
        "inquilinos",
        "contratos",
        "pagamentos",
        "manutencoes",
        "documentos"
    ]

    if tabela in tabelas_permitidas:
        conexao = conectar()
        conexao.execute(
            f"DELETE FROM {tabela} WHERE id = ?", (id,)
        )
        conexao.commit()
        conexao.close()

    return redirect("/")


if __name__ == "__main__":
    criar_banco()
    app.run(debug=True)
