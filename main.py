from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "academia_secreta"

# 1. CONEXÃO COM O BANCO DE DADOS
def obter_conexao():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="academia_db"
    )

# CRIAÇÃO AUTOMÁTICA DO BANCO AO INICIAR
try:
    conexao_inicial = mysql.connector.connect(host="localhost", user="root", password="root")
    cursor_inicial = conexao_inicial.cursor()
    cursor_inicial.execute("CREATE DATABASE IF NOT EXISTS academia_db")
    cursor_inicial.execute("USE academia_db")
    cursor_inicial.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            cpf VARCHAR(11) UNIQUE NOT NULL,
            plano VARCHAR(50) NOT NULL
        )
    """)
    
    # Pré-carrega dados se estiver vazio
    cursor_inicial.execute("SELECT COUNT(*) FROM alunos")
    if cursor_inicial.fetchone()[0] == 0:
        alunos_iniciais = [
            ('Natalia', '40192066828', 'Mensal'),
            ('Carol', '12345678901', 'Anual'),
            ('Leonardo', '5648952873', 'Trimestral')
        ]
        cursor_inicial.executemany("INSERT INTO alunos (nome, cpf, plano) VALUES (%s, %s, %s)", alunos_iniciais)
        conexao_inicial.commit()
    
    cursor_inicial.close()
    conexao_inicial.close()
except Exception as e:
    print(f"Erro inicial: {e}")

# 2. ROTAS DO SITE (WEB)
@app.route('/')
def index():
    conexao = obter_conexao()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM alunos")
    alunos = cursor.fetchall()
    cursor.close()
    conexao.close()
    return render_template('index.html', alunos=alunos)

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    nome = request.form['nome']
    cpf = request.form['cpf']
    plano = request.form['plano']
    
    if plano not in ["Mensal", "Trimestral", "Anual"]:
        return "Erro: Plano inválido!", 400
        
    try:
        conexao = obter_conexao()
        cursor = conexao.cursor()
        cursor.execute("INSERT INTO alunos (nome, cpf, plano) VALUES (%s, %s, %s)", (nome, cpf, plano))
        conexao.commit()
        cursor.close()
        conexao.close()
    except Exception as e:
        print(e)
        
    return redirect(url_for('index'))

@app.route('/deletar/<int:id>')
def deletar(id):
    conexao = obter_conexao()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM alunos WHERE id = %s", (id,))
    conexao.commit()
    cursor.close()
    conexao.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)