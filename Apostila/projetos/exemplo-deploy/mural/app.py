"""Mural de recados: um projeto Flask típico, pronto para o PythonAnywhere."""
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

import db

# Caminhos sempre a partir da pasta deste arquivo, nunca da "pasta atual".
PASTA = Path(__file__).resolve().parent
load_dotenv(PASTA / ".env")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-isto-no-env")


@app.route("/")
def lista():
    return render_template("lista.html", recados=db.listar())


@app.route("/novo", methods=["GET", "POST"])
def novo():
    if request.method == "POST":
        autor = request.form.get("autor", "").strip()
        texto = request.form.get("texto", "").strip()
        if not autor or not texto:
            flash("Preencha o nome e o recado.", "erro")
            return render_template("formulario.html", autor=autor, texto=texto)
        db.inserir(autor, texto)
        flash("Recado publicado!", "sucesso")
        return redirect(url_for("lista"))
    return render_template("formulario.html", autor="", texto="")


# Só roda no seu computador. No PythonAnywhere quem inicia o app é o arquivo WSGI.
if __name__ == "__main__":
    db.criar_tabelas()
    app.run(debug=True)
