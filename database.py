import sqlite3
from datetime import datetime

DB_NAME = "feedbackia.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Cria a tabela de feedbacks caso ainda não exista."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS feedbacks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_cliente TEXT,
            bem_atendido TEXT,
            problema_resolvido TEXT,
            nota INTEGER,
            mensagem TEXT,
            status TEXT DEFAULT 'Pendente',
            resposta_colaborador TEXT,
            criado_em TEXT,
            atualizado_em TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def criar_feedback(nome_cliente, bem_atendido, problema_resolvido, nota, mensagem):
    conn = get_connection()
    cursor = conn.cursor()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Define o status inicial: se o problema foi resolvido e a nota é boa, já fecha.
    status_inicial = "Resolvido" if problema_resolvido == "sim" and not mensagem else "Pendente"

    cursor.execute(
        """
        INSERT INTO feedbacks
        (nome_cliente, bem_atendido, problema_resolvido, nota, mensagem, status, criado_em, atualizado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (nome_cliente, bem_atendido, problema_resolvido, nota, mensagem, status_inicial, agora, agora),
    )
    conn.commit()
    feedback_id = cursor.lastrowid
    conn.close()
    return feedback_id


def listar_feedbacks(status=None):
    conn = get_connection()
    cursor = conn.cursor()
    if status:
        cursor.execute(
            "SELECT * FROM feedbacks WHERE status = ? ORDER BY criado_em DESC", (status,)
        )
    else:
        cursor.execute("SELECT * FROM feedbacks ORDER BY criado_em DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def buscar_feedback(feedback_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedbacks WHERE id = ?", (feedback_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def atualizar_status(feedback_id, status, resposta_colaborador=None):
    conn = get_connection()
    cursor = conn.cursor()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        """
        UPDATE feedbacks
        SET status = ?, resposta_colaborador = ?, atualizado_em = ?
        WHERE id = ?
        """,
        (status, resposta_colaborador, agora, feedback_id),
    )
    conn.commit()
    conn.close()
