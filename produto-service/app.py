from flask import Flask, jsonify, request

# importa OS para ler variaveis de ambiente, usadas no docker compose e kubernetes
import os

# Lib usada para conectar a aplicação python ao postgreesql
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

#le as variaveis de ambiente 
# se a variavel nao existir usa o valor padrão informado no segundo parametro
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "loja_db")
DB_USER = os.getenv("DB_USER", "loja_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "loja_pass")
DB_PORT = os.getenv("DB_PORT", "5432")

def conectar(): 
    """Abre um conexão com o banco PostgreSQL."""
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT
    )
    

def iniciar_banco():
    """Cria a Tabela de produtos caso ela ainda não exista e insere dados iniciais."""
    conexao = conectar()
    cursor = conexao.cursor()
    
    # Cria a tabela produtos apenas se ela ainda não existir
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id SERIAL PRIMARY KEY, 
            nome VARCHAR(120) NOT NULL,
            descricao TEXT,
            preco NUMERIC(10,2) NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0
        );
    """)
    
    #Verifica se ja exixtem produtos cadastrados.
    cursor.execute("SELECT COUNT(*) FROM produtos;")
    total = cursor.fetchone()[0]
    
    # insere produtos iniciais apenas se a tabela estiver vazia
    if total == 0:
        cursor.execute(""" 
            INSERT INTO produtos (nome, descricao, preco, estoque ) VALUES
            ('Sensor Industrial', 'Sensor utilizado em processos de automação', 120.00, 15),
            ('Motor Eletrico', 'Motor elétrico trafásico para aplicações industriais', 850.00, 8),
            ('CLP Compacto', 'Controlador lógico programável compacto', 1500.00, 5);                              
        """)
    
    # Cofirma as alterações no banco e fecha a conexao
    conexao.commit()
    cursor.close()
    conexao.close()
    
@app.route("/", methods=["GET"])
def inicio():
    """Rota Simples para verificar se o serviço esta em execução."""
    return jsonify({"mensagem": "Produto Service em execução"})

@app.route("/produtos", methods=["GET"])
def listar_produtos():
    """Lista todos os produtos cadastrados no banco."""
    conexao = conectar()
    cursor = conexao.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT id, nome, descricao, preco, estoque FROM produtos ORDER BY id;")
    produtos = cursor.fetchall()
    cursor.close()
    conexao.close()
    return jsonify(produtos)

@app.route("/produtos", methods=["POST"])
def cadastrar_produto():
    """Recebe dados em JSON e cadastra um novo produto."""
    dados = request.get_json()
    
    nome = dados.get("nome")
    descricao = dados.get("descricao")
    preco = dados.get("preco")
    estoque = dados.get("estoque", 0)
    
    # Validação simples dos campos obrigatorios.
    if not nome or preco is None:
        return jsonify ({"erro": "Nome e preço são obrigatorios"}), 400
    
    conexao = conectar()
    cursor = conexao.cursor(cursor_factory=RealDictCursor)       
    
    # Usa parametros (%s) para evitar montagem direta de sql com dados do usuario
    cursor.execute("""
        INSERT INTO produtos (nome, descricao, preco, estoque)
        VALUES (%s,%s,%s,%s)
        RETURNING id, nome, descricao, preco, estoque;
    """, (nome, descricao, preco, estoque))
    
    produto = cursor.fetchone()
    conexao.commit()
    cursor.close()
    conexao.close()
    
    return jsonify(produto), 201

@app.route("/produtos/<int:id_produto>", methods=["GET"])
def buscar_produto(id_produto):
    """Busca um produto pelo ID informado na URL."""
    conexao = conectar()
    cursor = conexao.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        "SELECT id, nome, descricao, preco, estoque FROM produtos WHERE id = %s;",
        (id_produto,)
    )
    
    produto = cursor.fetchone()
    cursor.close()
    conexao.close()
    
    if produto: 
        return jsonify(produto)
    
    return jsonify({"erro": "Produto não encontrado"}), 404

if __name__ == "__main__":
    # ao iniciar o contêiner, prepara a tabela antes de abrir o servidor flask.
    iniciar_banco()
    app.run(host="0.0.0.0", port=5001)