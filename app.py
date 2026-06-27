from flask import Flask, render_template, request, redirect, url_for, jsonify
import database

app = Flask(__name__)

# Garante que o banco de dados e a tabela existam ao iniciar a aplicação
database.init_db()


# ---------- ROTAS DO CLIENTE (CHATBOT) ----------

@app.route("/")
def chatbot():
    """Tela do chatbot que o cliente acessa para dar feedback."""
    return render_template("chatbot.html")


@app.route("/enviar-feedback", methods=["POST"])
def enviar_feedback():
    """Recebe os dados do formulário do chatbot e salva no banco."""
    nome_cliente = request.form.get("nome_cliente", "Cliente anônimo")
    bem_atendido = request.form.get("bem_atendido")
    problema_resolvido = request.form.get("problema_resolvido")
    nota = request.form.get("nota")
    mensagem = request.form.get("mensagem", "").strip()

    # Limita o tamanho da mensagem mesmo que o front seja burlado
    mensagem = mensagem[:500]

    problema_negativo = (
        bem_atendido == "nao"
        or problema_resolvido == "nao"
        or (nota and int(nota) <= 3)
    )

    # Se o caso exige explicação, exige um mínimo de 10 caracteres reais
    if problema_negativo and len(mensagem) < 10:
        mensagem = mensagem or "(cliente não detalhou o problema)"

    feedback_id = database.criar_feedback(
        nome_cliente=nome_cliente,
        bem_atendido=bem_atendido,
        problema_resolvido=problema_resolvido,
        nota=int(nota) if nota else None,
        mensagem=mensagem,
    )

    precisa_atendimento = problema_resolvido == "nao" or bool(mensagem)

    return render_template(
        "obrigado.html",
        precisa_atendimento=precisa_atendimento,
    )


# ---------- ROTAS DO COLABORADOR (PAINEL) ----------

@app.route("/painel")
def painel():
    """Painel interno onde o colaborador vê e gerencia os feedbacks."""
    filtro_status = request.args.get("status")
    feedbacks = database.listar_feedbacks(status=filtro_status)
    return render_template("painel.html", feedbacks=feedbacks, filtro_status=filtro_status)


@app.route("/painel/feedback/<int:feedback_id>")
def detalhe_feedback(feedback_id):
    """Tela de detalhe de um feedback específico, com opção de responder."""
    feedback = database.buscar_feedback(feedback_id)
    if not feedback:
        return redirect(url_for("painel"))
    return render_template("detalhe.html", feedback=feedback)


@app.route("/painel/feedback/<int:feedback_id>/responder", methods=["POST"])
def responder_feedback(feedback_id):
    """Colaborador responde e marca o status do atendimento."""
    resposta = request.form.get("resposta_colaborador", "").strip()
    novo_status = request.form.get("status", "Resolvido")
    database.atualizar_status(feedback_id, status=novo_status, resposta_colaborador=resposta)
    return redirect(url_for("painel"))


@app.route("/painel/feedback/<int:feedback_id>/status", methods=["POST"])
def alterar_status_rapido(feedback_id):
    """Alterna rapidamente o status entre Pendente e Resolvido (usado via botão na lista)."""
    novo_status = request.form.get("status")
    feedback = database.buscar_feedback(feedback_id)
    resposta_atual = feedback["resposta_colaborador"] if feedback else None
    database.atualizar_status(feedback_id, status=novo_status, resposta_colaborador=resposta_atual)
    return redirect(url_for("painel"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
