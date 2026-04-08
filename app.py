# APP.PY completo FUNCIONANDO 

# app = Flask
# imports
# CRIA A INSTÂNCIA DO FLASK
# DEFINIR A CHAVE SECRETA PARA SESSÕES E FLASH
# CONEXÃO COM BANCO - get_db()
# PROTEÇÃO ADMIN

# 👇 AQUI ENTRA:
# Usuarios LN:110
# Excluir Usu. LN:145
# Editar Usu. LN:186
# CRIAR ADMIN LN:234

# HOME LN:279
# login LN:298
# logout LN:356
# registrar LN:371

# 👇 DEPOIS:
# Clientes LN:452
# Cadastra LN:503
# Editar LN:593
# Excluir LN:705

# Fornecedores LN:769
# Cadastra LN:822
# Editar LN:909
# Excluir LN:1011

# Estoque LN:1052
# Cadastra LN:1117
# Editar LN:1195
# Excluir LN:1316

# Vendas LN:1355
# Cadastra LN:1410
# Editar LN:1544
# Excluir LN:1683

# Vendedor LN:1724
# Cadastra LN:1764
# Editar LN:1827
# Excluir LN:1888

# Cad. Admin. LN:1928
# Rota app.run LN:1977


# - flash: Mensagens temporárias (sucesso/erro)
from flask import Flask, render_template, request, redirect, url_for, session, flash

# import mysql.connector : Biblioteca para conectar ao MySQL
import mysql.connector

# from werkzeug.security... : Funções de segurança para senhas
# - generate_password_hash: Criptografa senha para armazenar no BD
# - check_password_hash: Verifica senha informada vs hash armazenado
from werkzeug.security import generate_password_hash, check_password_hash

# Linhas vazias: Espaçamento para legibilidade (preservado)




# ===== INICIALIZAÇÃO DO APP =====
# 🔹 CRIA A INSTÂNCIA DO FLASK
# app = Flask(__name__) : Cria a aplicação Flask; __name__ refere-se ao módulo atual
app = Flask(__name__)



# 🔹 DEFINIR A CHAVE SECRETA PARA SESSÕES E FLASH
# app.secret_key = ... : Define chave secreta para criptografar cookies/sessões (segurança)
app.secret_key = 'chave_secreta_loja'




# ===== FUNÇÕES AUXILIARES =====
# 🔌 CONEXÃO COM BANCO
# def get_db(): : Função que retorna conexão MySQL reutilizável
def get_db():
    # mysql.connector.connect(...) : Configura e abre conexão com banco "lojinha_da_mimi"
    # - host="localhost": Servidor MySQL local (XAMPP)
    # - user="root", password="": Credenciais padrão XAMPP
    # - database="lojinha_da_mimi": Nome do banco de dados da loja
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="lojinha_da_mimi"
    )




# 🔒 PROTEÇÃO ADMIN
# def somente_admin(): : Verifica se usuário logado é admin (proteção de rotas)
def somente_admin():
    # 'usuario' in session : Verifica se há usuário na sessão
    # session.get('tipo') == 'admin' : Confirma tipo 'admin' na sessão
    return 'usuario' in session and session.get('tipo') == 'admin'





#===========USUARIOS===================
# Rota para listar todos os usuários (apenas admin)





@app.route('/usuarios')
# def usuarios(): : Função handler da rota GET /usuarios
def usuarios():
    # if not somente_admin(): : Verifica permissão admin; redireciona para login se não
    if not somente_admin():
        return redirect(url_for('login'))

    # conn = get_db() : Obtém conexão com banco
    conn = get_db()
    # cursor = ... dictionary=True : Cursor que retorna resultados como dicionários
    cursor = conn.cursor(dictionary=True, buffered=True)

    # cursor.execute(...) : Executa query SQL para buscar usuários (id, usuario, email, tipo)
    cursor.execute("SELECT id, usuario, email, tipo FROM login")
    # lista_usuarios = cursor.fetchall() : Busca todos os resultados
    lista_usuarios = cursor.fetchall()

    # cursor.close(); conn.close() : Fecha cursor e conexão (boa prática)
    cursor.close()
    conn.close()

    # render_template(...) : Renderiza template com lista de usuários
    return render_template('usuarios.html', usuarios=lista_usuarios)





# =============== Excluir USUARIO ===================
# Rota para excluir usuário específico (apenas admin)





@app.route('/excluir_usuario/<int:id>')
# def excluir_usuario(id): : Handler para DELETE /excluir_usuario/{id}
def excluir_usuario(id):
    # Verifica sessão admin (duplicado para segurança)
    if 'usuario' not in session or session.get('tipo') != 'admin':
        return redirect(url_for('login'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True, buffered=True)

    # Busca usuário pelo ID para verificações
    cursor.execute("SELECT * FROM login WHERE id = %s", (id,))
    user = cursor.fetchone()

    # Proteção: Não permite admin excluir a si mesmo
    if user['usuario'] == session['usuario']:
        cursor.close()
        conn.close()
        return "Você não pode excluir a si mesmo!"

    # DELETE do usuário
    cursor.execute("DELETE FROM login WHERE id = %s", (id,))
    conn.commit()  # Salva alteração

    cursor.close()
    conn.close()

    # Redireciona para lista de usuários
    return redirect(url_for('usuarios'))





# ============= EDITAR USUARIO ====================
# Rota para editar usuário (GET carrega form, POST atualiza; apenas admin)





@app.route('/editar_usuario/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
    if 'usuario' not in session or session.get('tipo') != 'admin':
        return redirect(url_for('login'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True, buffered=True)

    # 🔍 buscar usuário (GET inicial)
    cursor.execute("SELECT * FROM login WHERE id = %s", (id,))
    user = cursor.fetchone()

    # if request.method == 'POST': : Processa formulário submetido
    if request.method == 'POST':
        # Pega dados do form
        usuario = request.form.get('usuario')
        email = request.form.get('email')
        tipo = request.form.get('tipo')

        # UPDATE no banco
        cursor.execute(
            "UPDATE login SET usuario=%s, email=%s, tipo=%s WHERE id=%s",
            (usuario, email, tipo, id)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('usuarios'))

    cursor.close()
    conn.close()

    # Renderiza form de edição com dados atuais
    return render_template('editar_usuario.html', user=user)





#=============CRIAR ADMIN====================
# Rota para criar novo admin (GET form, POST insere; apenas admin logado)






@app.route('/criar_admin', methods=['GET', 'POST'])  # Define a rota /criar_admin e permite requisições GET e POST
def criar_admin():  # Função que será executada ao acessar essa rota

    # Verifica se o usuário está logado e se é do tipo admin
    if 'usuario' not in session or session.get('tipo') != 'admin':
        return redirect(url_for('login'))  # Se não for admin, redireciona para a tela de login

    # Processa dados enviados pelo formulário (POST)
    if request.method == 'POST':
        usuario = request.form.get('usuario')  # Captura o nome de usuário digitado no formulário
        email = request.form.get('email')  # Captura o email do formulário
        senha = generate_password_hash(request.form.get('senha'))  # Criptografa (hash) a senha digitada

        tipo = 'admin'  # Define o tipo de usuário como admin (fixo)

        conn = get_db()  # Abre conexão com o banco de dados
        cursor = conn.cursor()  # Cria um cursor para executar comandos SQL

        # Executa o comando SQL para inserir um novo usuário admin na tabela login
        cursor.execute(
            "INSERT INTO login (usuario, email, senha, tipo) VALUES (%s, %s, %s, %s)",
            (usuario, email, senha, tipo)  # Valores que serão inseridos na tabela
        )

        conn.commit()  # Salva as alterações no banco de dados
        cursor.close()  # Fecha o cursor
        conn.close()  # Fecha a conexão com o banco

        return redirect(url_for('usuarios'))  # Após cadastrar, redireciona para a lista de usuários

    # Caso seja GET (abrir a página), apenas renderiza o formulário vazio
    return render_template('criar_admin.html')





# ================= HOME =================
# Rota principal '/' (dashboard)





@app.route('/')
def index():
    # Redireciona não-logados para login
    if 'usuario' not in session:
        return redirect(url_for('login'))

    return render_template('index.html')





# ================= LOGIN =================
# Autenticação de usuário





@app.route('/login', methods=['GET', 'POST'])  # Define a rota /login e permite métodos GET (abrir página) e POST (enviar formulário)
def login():  # Função que será executada quando a rota for acessada

    # Já logado? Vai para home
    if 'usuario' in session:  # Verifica se já existe um usuário logado na sessão
        return redirect(url_for('index'))  # Se sim, redireciona para a página inicial

    if request.method == 'POST':  # Verifica se o formulário foi enviado
        email = request.form.get('email')  # Captura o email digitado no formulário
        senha = request.form.get('senha')  # Captura a senha digitada no formulário

        # Validação básica
        if not email or not senha:  # Verifica se algum campo está vazio
            return "Preencha todos os campos!"  # Retorna mensagem de erro simples

        db = get_db()  # Abre conexão com o banco de dados
        cursor = db.cursor(dictionary=True, buffered=True)  
        # Cria cursor:
        # dictionary=True → retorna dados como dicionário (user['email'])
        # buffered=True → evita erro ao fazer múltiplas consultas

        # Busca por email
        cursor.execute("SELECT * FROM login WHERE email = %s", (email,))  
        # Executa consulta para buscar usuário pelo email

        user = cursor.fetchone()  # Pega o primeiro resultado da consulta (ou None se não existir)

        cursor.close()  # Fecha o cursor
        db.close()  # Fecha a conexão com o banco

        # Verifica hash da senha
        if user and check_password_hash(user['senha'], senha):
            # Verifica:
            # 1. Se o usuário existe
            # 2. Se a senha digitada corresponde ao hash salvo no banco

            # Sucesso: armazena na sessão
            session['usuario'] = user['usuario']  # Guarda o nome do usuário na sessão
            session['tipo'] = user['tipo']  # Guarda o tipo (admin ou vendedor)

            return redirect(url_for('index'))  # Redireciona para a página inicial

        else:
            return "Email ou senha incorretos!"  # Caso falhe, retorna erro

    # GET: form de login
    return render_template('login.html')  # Se for GET, apenas mostra a tela de login




# ================= LOGOUT =================
# Limpa sessão e redireciona





@app.route('/logout')
def logout():
    session.clear()  # Remove todos os dados da sessão
    return redirect(url_for('login'))




# ================= REGISTRAR =================
# Cadastro de novos vendedores (não-admin)





@app.route('/registrar', methods=['GET', 'POST'])  
# Define a rota /registrar e permite GET (abrir página) e POST (enviar formulário)

def registrar():  # Função executada ao acessar a rota

    if request.method == 'POST':  
        # Verifica se o formulário foi enviado

        usuario = request.form.get('usuario')  
        # Captura o nome de usuário digitado

        email = request.form.get('email')  
        # Captura o email digitado

        senha = request.form.get('senha')  
        # Captura a senha digitada

        # Validação
        if not usuario or not email or not senha:  
            # Verifica se algum campo está vazio
            return "Preencha todos os campos!"  
            # Retorna mensagem de erro simples

        senha_hash = generate_password_hash(senha)  
        # Criptografa a senha antes de salvar no banco (segurança)

        conn = get_db()  
        # Abre conexão com o banco de dados

        cursor = conn.cursor(buffered=True)  
        # Cria cursor para executar SQL
        # buffered=True evita erros ao reutilizar o cursor

        # Verifica duplicata
        cursor.execute(
            "SELECT * FROM login WHERE usuario = %s OR email = %s",
            (usuario, email)
        )
        # Verifica se já existe um usuário com o mesmo nome OU email

        if cursor.fetchone():  
            # Se encontrar algum registro (duplicado)
            cursor.close()  
            conn.close()  
            return "Usuário ou email já cadastrado!"  
            # Retorna erro e não permite cadastro duplicado

        # INSERT como 'vendedor'
        cursor.execute(
            "INSERT INTO login (usuario, email, senha, tipo) VALUES (%s, %s, %s, %s)",
            (usuario, email, senha_hash, 'vendedor')
        )
        # Insere novo usuário no banco:
        # - senha já criptografada
        # - tipo fixo como 'vendedor'

        conn.commit()  
        # Salva alterações no banco

        cursor.close()  
        # Fecha cursor

        conn.close()  
        # Fecha conexão

        return redirect(url_for('login'))  
        # Após cadastro, redireciona para a tela de login

    return render_template('registrar.html')  
    # Se for GET, apenas exibe o formulário de cadastro




# ================= CLIENTES =================
# Lista clientes com endereços





@app.route('/clientes')  
# Define a rota /clientes, que será acessada para visualizar a lista de clientes

def clientes():  
# Função executada quando a rota é acessada

    if 'usuario' not in session:  
        # Verifica se existe um usuário logado na sessão
        return redirect(url_for('login'))  
        # Se não estiver logado, redireciona para a página de login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True, buffered=True)  
    # Cria cursor:
    # dictionary=True → retorna resultados como dicionário (ex: cliente['nome'])
    # buffered=True → permite múltiplas operações sem erro

    # JOIN cliente + endereco
    cursor.execute("""
        SELECT c.id, c.nome, c.cpf, e.rua, e.numero, e.cep, e.cidade, e.complemento
        FROM cliente c
        LEFT JOIN endereco e ON c.endereco_id = e.id
    """)
    # Executa uma consulta SQL que:
    # - Busca dados da tabela cliente (c)
    # - Junta com a tabela endereco (e)
    # - LEFT JOIN garante que mesmo clientes sem endereço apareçam
    # - Retorna dados completos do cliente + endereço

    dados = cursor.fetchall()  
    # Pega todos os resultados da consulta e armazena em uma lista

    db.close()  
    # Fecha a conexão com o banco

    return render_template('clientes.html', clientes=dados)  
    # Envia os dados para o template clientes.html
    # A variável "clientes" será usada no HTML para exibir a lista




# ================= CADASTRAR CLIENTE =================
# Insere cliente + endereço






@app.route('/cadastrar_cliente', methods=['GET','POST'])  
# Define a rota /cadastrar_cliente e permite GET (abrir formulário) e POST (enviar dados)

def cadastrar_cliente():  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    if request.method == 'POST':  
        # Verifica se o formulário foi enviado

        db = get_db()  
        # Abre conexão com o banco de dados

        cursor = db.cursor(buffered=True)  
        # Cria cursor para executar comandos SQL
        # buffered=True evita erros ao reutilizar consultas

        # Inserir endereço PRIMEIRO (chave estrangeira)
        cursor.execute("""
            INSERT INTO endereco (rua, numero, cep, cidade, complemento)
            VALUES (%s,%s,%s,%s,%s)
        """, (
            request.form['rua'],  
            # Captura a rua do formulário

            request.form['numero'],  
            # Captura o número

            request.form['cep'],  
            # Captura o CEP

            request.form['cidade'],  
            # Captura a cidade

            request.form['complemento']  
            # Captura o complemento (opcional)
        ))
        # Insere os dados na tabela endereco

        endereco_id = cursor.lastrowid  
        # Pega o ID do endereço recém inserido (muito importante!)
        # Esse ID será usado como chave estrangeira no cliente

        # Inserir cliente com FK
        cursor.execute("""
            INSERT INTO cliente (nome, cpf, endereco_id)
            VALUES (%s,%s,%s)
        """, (
            request.form['nome'],  
            # Nome do cliente

            request.form['cpf'],  
            # CPF do cliente

            endereco_id  
            # FK que liga cliente ao endereço
        ))
        # Insere o cliente já associado ao endereço

        db.commit()  
        # Salva todas as alterações no banco

        db.close()  
        # Fecha a conexão com o banco

        flash("Cliente cadastrado com sucesso!", "success")  
        # Envia mensagem de sucesso para o front-end (precisa do flash configurado)

        return redirect(url_for('clientes'))  
        # Redireciona para a lista de clientes

    return render_template('cadastrar_cliente.html')  
    # Se for GET, apenas exibe o formulário de cadastro





# ================= EDITAR CLIENTE =================
# Atualiza cliente + endereço






@app.route('/editar_cliente/<int:id>', methods=['GET', 'POST'])  
# Define a rota /editar_cliente passando o ID do cliente na URL
# Permite GET (abrir formulário) e POST (salvar alterações)

def editar_cliente(id):  
# Função executada quando a rota é acessada, recebendo o ID do cliente

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True, buffered=True)  
    # Cria cursor:
    # dictionary=True → retorna resultados como dicionário (cliente['nome'])
    # buffered=True → evita erros em múltiplas consultas

    if request.method == 'POST':  
        # Se o formulário foi enviado (clicou em salvar)

        # Atualiza cliente
        cursor.execute("""
            UPDATE cliente
            SET nome=%s, cpf=%s
            WHERE id=%s
        """, (
            request.form['nome'],  
            # Novo nome digitado

            request.form['cpf'],  
            # Novo CPF digitado

            id  
            # ID do cliente que será atualizado
        ))
        # Atualiza os dados básicos do cliente

        # Atualiza endereço
        endereco_id = request.form['endereco_id']  
        # Pega o ID do endereço (campo oculto no formulário)

        cursor.execute("""
            UPDATE endereco
            SET rua=%s, numero=%s, cep=%s, cidade=%s, complemento=%s
            WHERE id=%s
        """, (
            request.form['rua'],  
            # Nova rua

            request.form['numero'],  
            # Novo número

            request.form['cep'],  
            # Novo CEP

            request.form['cidade'],  
            # Nova cidade

            request.form['complemento'],  
            # Novo complemento

            endereco_id  
            # ID do endereço que será atualizado
        ))
        # Atualiza os dados do endereço vinculado ao cliente

        db.commit()  
        # Salva todas as alterações no banco

        db.close()  
        # Fecha a conexão

        flash("Cliente atualizado com sucesso!", "success")  
        # Envia mensagem de sucesso para o front-end

        return redirect(url_for('clientes'))  
        # Redireciona para a lista de clientes

    # GET: busca cliente + endereço
    cursor.execute("""
        SELECT c.id, c.nome, c.cpf, e.id AS endereco_id, e.rua, e.numero, e.cep, e.cidade, e.complemento
        FROM cliente c
        LEFT JOIN endereco e ON c.endereco_id = e.id
        WHERE c.id=%s
    """, (id,))
    # Busca os dados do cliente junto com o endereço (JOIN)

    cliente = cursor.fetchone()  
    # Pega apenas um resultado (o cliente específico)

    db.close()  
    # Fecha a conexão

    return render_template('editar_cliente.html', cliente=cliente)  
    # Envia os dados para o template preencher o formulário automaticamente






# ================= EXCLUIR CLIENTE =================
# Deleta cliente se sem vendas





@app.route('/excluir_cliente/<int:id>')  
# Define a rota /excluir_cliente recebendo o ID do cliente pela URL

def excluir_cliente(id):  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(buffered=True)  
    # Cria cursor para executar comandos SQL
    # buffered=True evita erros em consultas consecutivas

    # Verifica dependência (vendas)
    cursor.execute("SELECT COUNT(*) FROM vendas WHERE cliente_id=%s", (id,))  
    # Conta quantas vendas estão associadas a esse cliente

    vendas = cursor.fetchone()[0]  
    # Pega o resultado da contagem (quantidade de vendas)

    if vendas > 0:  
        # Se existir pelo menos uma venda vinculada ao cliente

        db.close()  
        # Fecha a conexão com o banco

        flash("Não é possível excluir este cliente porque existem vendas registradas.", "danger")  
        # Envia mensagem de erro para o front-end

        return redirect(url_for('clientes'))  
        # Redireciona de volta para a lista de clientes

    # DELETE
    cursor.execute("DELETE FROM cliente WHERE id=%s", (id,))  
    # Executa a exclusão do cliente no banco

    db.commit()  
    # Confirma a exclusão

    db.close()  
    # Fecha a conexão

    flash("Cliente excluído com sucesso.", "success")  
    # Envia mensagem de sucesso para o usuário

    return redirect(url_for('clientes'))  
    # Redireciona para a lista de clientes atualizada





# ================= FORNECEDORES =================
# Lista fornecedores com endereços






@app.route('/fornecedores')  
# Define a rota /fornecedores, usada para visualizar a lista de fornecedores

def fornecedores():  
# Função executada quando essa rota é acessada

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver logado, redireciona para a tela de login
    
    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True)  
    # Cria cursor:
    # dictionary=True → retorna os dados como dicionário (ex: fornecedor['nome'])

    # JOIN fornecedor + endereco
    cursor.execute("""
        SELECT fornecedor.*, endereco.rua, endereco.numero, endereco.cidade
        FROM fornecedor
        LEFT JOIN endereco ON fornecedor.endereco_id = endereco.id
    """)
    # Executa uma consulta SQL que:
    # - Busca todos os dados da tabela fornecedor (*)
    # - Junta com a tabela endereco
    # - LEFT JOIN garante que mesmo fornecedores sem endereço apareçam
    # - Retorna rua, número e cidade do endereço

    dados = cursor.fetchall()  
    # Pega todos os resultados da consulta e armazena em uma lista

    db.close()  
    # Fecha a conexão com o banco

    return render_template('fornecedores.html', fornecedores=dados)  
    # Envia os dados para o template fornecedores.html
    # A variável "fornecedores" será usada no HTML para exibir a lista






# =============== CADASTRAR FORNECEDORES ====================
# Similar a cliente: endereço primeiro, depois fornecedor





@app.route('/cadastrar_fornecedor', methods=['GET','POST'])  
# Define a rota /cadastrar_fornecedor aceitando requisições GET (abrir formulário)
# e POST (enviar dados do formulário)

def cadastrar_fornecedor():  
# Função que será executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login
    
    if request.method == 'POST':  
        # Se o formulário foi enviado

        db = get_db()  
        # Abre conexão com o banco de dados

        cursor = db.cursor()  
        # Cria o cursor para executar comandos SQL

        # 1️⃣ salvar endereço primeiro
        cursor.execute("""
            INSERT INTO endereco (rua, numero, cep, cidade, complemento)
            VALUES (%s,%s,%s,%s,%s)
        """, (
            request.form['rua'],  
            # Captura o valor do campo "rua" do formulário

            request.form['numero'],  
            # Captura o número

            request.form['cep'],  
            # Captura o CEP

            request.form['cidade'],  
            # Captura a cidade

            request.form['complemento']  
            # Captura o complemento (opcional)
        ))
        # Insere os dados na tabela endereco

        endereco_id = cursor.lastrowid  
        # 🔥 Pega automaticamente o ID do endereço recém-criado
        # Isso é essencial para criar o relacionamento (chave estrangeira)

        # 2️⃣ salvar fornecedor com esse ID
        cursor.execute("""
            INSERT INTO fornecedor (nome, cnpj, endereco_id)
            VALUES (%s,%s,%s)
        """, (
            request.form['nome'],  
            # Nome do fornecedor

            request.form['cnpj'],  
            # CNPJ do fornecedor

            endereco_id  
            # FK → liga fornecedor ao endereço criado acima
        ))

        db.commit()  
        # Confirma as alterações no banco

        db.close()  
        # Fecha a conexão com o banco

        return redirect(url_for('fornecedores'))  
        # Redireciona para a página de listagem de fornecedores

    return render_template('cadastrar_fornecedor.html')  
    # Se for GET, apenas exibe o formulário de cadastro







# =============== EDITAR FORNECEDORES ======================
# Atualiza fornecedor + endereço






@app.route('/editar_fornecedor/<int:id>', methods=['GET', 'POST'])  
# Define a rota para editar fornecedor, recebendo o ID pela URL
# Aceita GET (abrir formulário) e POST (salvar alterações)

def editar_fornecedor(id):  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver logado, redireciona para login

    db = get_db()  
    # Abre conexão com o banco

    cursor = db.cursor(dictionary=True)  
    # Cria cursor com retorno em formato de dicionário

    if request.method == 'POST':  
        # Se o formulário foi enviado

        # Atualiza fornecedor
        cursor.execute("""
            UPDATE fornecedor 
            SET nome=%s, cnpj=%s 
            WHERE id=%s
        """, (
            request.form['nome'],  
            # Novo nome do fornecedor

            request.form['cnpj'],  
            # Novo CNPJ

            id  
            # ID do fornecedor que será atualizado
        ))

        # Atualiza endereço
        cursor.execute("""
            UPDATE endereco 
            SET rua=%s, numero=%s, cep=%s, cidade=%s, complemento=%s
            WHERE id=%s
        """, (
            request.form['rua'],  
            # Rua informada no formulário

            request.form['numero'],  
            # Número

            request.form['cep'],  
            # CEP

            request.form['cidade'],  
            # Cidade

            request.form['complemento'],  
            # Complemento

            request.form['endereco_id']  
            # ID do endereço (chave estrangeira)
        ))

        db.commit()  
        # Confirma as alterações no banco

        db.close()  
        # Fecha a conexão

        return redirect(url_for('fornecedores'))  
        # Redireciona para a lista de fornecedores

    # GET (carregar dados)
    cursor.execute("""
        SELECT fornecedor.*, endereco.*
        FROM fornecedor
        LEFT JOIN endereco ON fornecedor.endereco_id = endereco.id
        WHERE fornecedor.id = %s
    """, (id,))
    # Busca os dados do fornecedor + endereço para preencher o formulário

    fornecedor = cursor.fetchone()  
    # Armazena os dados retornados

    db.close()  
    # Fecha a conexão

    return render_template('editar_fornecedor.html', fornecedor=fornecedor)  
    # Envia os dados para o HTML preencher automaticamente os campos






# ============== EXCLUIR FORNECEDORES ==================
# DELETE simples (sem verificação de dependência aqui)






@app.route('/excluir_fornecedor/<int:id>')  
# Define a rota para excluir um fornecedor, recebendo o ID pela URL

def excluir_fornecedor(id):  
# Função executada quando essa rota é acessada

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor()  
    # Cria o cursor para executar comandos SQL

    cursor.execute("DELETE FROM fornecedor WHERE id=%s", (id,))  
    # Executa a exclusão do fornecedor com base no ID

    db.commit()  
    # Confirma a exclusão no banco

    db.close()  
    # Fecha a conexão com o banco

    return redirect(url_for('fornecedores'))  
    # Redireciona para a lista de fornecedores





# ================= ESTOQUE =================
# Lista estoque com nome do fornecedor + lucro calculado





@app.route('/estoque')  
# Define a rota /estoque, responsável por exibir os produtos cadastrados

def estoque():  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True)  
    # Cria cursor que retorna os dados como dicionário

    # JOIN estoque + fornecedor
    cursor.execute("""
        SELECT estoque.*, fornecedor.nome AS fornecedor_nome
        FROM estoque
        LEFT JOIN fornecedor ON estoque.fornecedor_id = fornecedor.id
    """)
    # Consulta SQL que:
    # - Busca todos os dados da tabela estoque (*)
    # - Junta com a tabela fornecedor
    # - Traz o nome do fornecedor como "fornecedor_nome"
    # - LEFT JOIN garante que itens sem fornecedor ainda apareçam

    dados = cursor.fetchall()  
    # Armazena todos os resultados em uma lista

    # 🔥 TRATAMENTO DE NULL + LUCRO
    # Loop para calcular lucro por item (preco - preco_fornecedor)
    for item in dados:  
        # Percorre cada item do estoque

        preco = item['preco'] or 0  
        # Se preco for NULL, usa 0 (evita erro)

        preco_f = item['preco_fornecedor'] or 0  
        # Se preco do fornecedor for NULL, usa 0

        item['lucro'] = preco - preco_f  
        # Calcula o lucro e adiciona no dicionário

    db.close()  
    # Fecha conexão com o banco

    return render_template('estoque.html', estoque=dados)  
    # Envia os dados para o HTML
    # A variável "estoque" será usada para exibir os produtos






# =============== CADASTRAR ESTOQUE ===========================
# Form com select de fornecedores





@app.route('/cadastrar_estoque', methods=['GET', 'POST'])  
# Define a rota para cadastrar produtos no estoque
# Aceita GET (abrir formulário) e POST (enviar dados)

def cadastrar_estoque():  
# Função executada ao acessar a rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor()  
    # Cria cursor para executar comandos SQL

    if request.method == 'POST':  
        # Se o formulário foi enviado

        produto = request.form['produto']  
        # Nome do produto

        quantidade = request.form['quantidade']  
        # Quantidade em estoque

        preco = request.form['preco'] or 0  
        # Preço de venda (se vazio, vira 0)

        preco_fornecedor = request.form['preco_fornecedor'] or 0  
        # Preço de custo (se vazio, vira 0)

        fornecedor_id = request.form['fornecedor_id']  
        # ID do fornecedor (chave estrangeira)

        # INSERT completo
        cursor.execute("""
            INSERT INTO estoque 
            (produto, quantidade, preco, preco_fornecedor, fornecedor_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (produto, quantidade, preco, preco_fornecedor, fornecedor_id))
        # Insere os dados na tabela estoque

        db.commit()  
        # Confirma a inserção no banco

        db.close()  
        # Fecha conexão

        return redirect('/estoque')  
        # Redireciona para a página de estoque

    # Carrega lista de fornecedores para select
    cursor.execute("SELECT id, nome FROM fornecedor")  
    # Busca todos os fornecedores para popular o <select> no formulário

    fornecedores = cursor.fetchall()  
    # Armazena os fornecedores em uma lista

    db.close()  
    # Fecha a conexão

    return render_template('cadastrar_estoque.html', fornecedores=fornecedores)  
    # Envia a lista de fornecedores para o HTML






# ===================== EDITAR ESTOQUE ==========================
# Edição com validações de fornecedor





@app.route('/editar_estoque/<int:id>', methods=['GET', 'POST'])  
# Define a rota para editar um produto do estoque, recebendo o ID pela URL
# Aceita GET (abrir formulário) e POST (salvar alterações)

def editar_estoque(id):  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True, buffered=True)  
    # 🔥 Usa dicionário (facilita no HTML) e buffered=True (evita erro de cursor ocupado)

    if request.method == 'POST':  
        # Se o formulário foi enviado

        produto = request.form['produto']  
        # Nome do produto

        quantidade = request.form['quantidade']  
        # Quantidade em estoque

        preco = request.form['preco'] or 0  
        # Preço de venda (se vazio vira 0)

        preco_fornecedor = request.form['preco_fornecedor'] or 0  
        # Preço de custo (se vazio vira 0)

        fornecedor_id = request.form.get('fornecedor_id')  
        # Pega o fornecedor selecionado (pode vir vazio)

        print("Fornecedor selecionado:", fornecedor_id)  
        # Debug para verificar o valor no terminal

        if not fornecedor_id:  
            # Se não foi selecionado fornecedor

            db.close()  
            # Fecha conexão

            return "Erro: selecione um fornecedor!"  
            # Retorna erro simples

        fornecedor_id = int(fornecedor_id)  
        # Converte para inteiro (evita erro no banco)

        # Valida existência do fornecedor
        cursor.execute("SELECT id FROM fornecedor WHERE id=%s", (fornecedor_id,))  
        # Verifica se o fornecedor existe

        if not cursor.fetchone():  
            # Se não existir

            db.close()  
            # Fecha conexão

            return "Erro: fornecedor inválido!"  
            # Retorna erro

        # UPDATE
        cursor.execute("""
        UPDATE estoque SET
        produto=%s,
        quantidade=%s,
        preco=%s,
        preco_fornecedor=%s,
        fornecedor_id=%s
        WHERE id=%s
         """, (produto, quantidade, preco, preco_fornecedor, fornecedor_id, id))
        # Atualiza todos os dados do produto no banco

        db.commit()  
        # Confirma alterações

        db.close()  
        # Fecha conexão

        return redirect('/estoque')  
        # Redireciona para a lista de estoque

    # 🔽 GET
    cursor.execute("SELECT * FROM estoque WHERE id=%s", (id,))  
    # Busca os dados do produto que será editado

    produto = cursor.fetchone()  
    # Armazena os dados do produto

    cursor.execute("SELECT id, nome FROM fornecedor")  
    # Busca todos os fornecedores (para o select)

    fornecedores = cursor.fetchall()  
    # Lista de fornecedores

    db.close()  
    # Fecha conexão

    return render_template('editar_estoque.html',
                           produto=produto,
                           fornecedores=fornecedores)  
    # Envia os dados para o HTML:
    # - produto → preencher campos
    # - fornecedores → popular o select







# ================= EXCLUIR ESTOQUE ======================
# DELETE simples





@app.route('/excluir_estoque/<int:id>')  
# Define a rota para excluir um item do estoque, recebendo o ID pela URL

def excluir_estoque(id):  
# Função executada quando essa rota é acessada

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver logado, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor()  
    # Cria o cursor para executar comandos SQL

    cursor.execute("DELETE FROM estoque WHERE id=%s", (id,))  
    # Executa a exclusão do item do estoque com base no ID

    db.commit()  
    # Confirma a exclusão no banco

    db.close()  
    # Fecha a conexão com o banco

    return redirect('/estoque')  
    # Redireciona para a página de estoque atualizada




# ================= VENDAS =================
# Lista vendas com JOINs (cliente, produto, vendedor)





@app.route('/vendas')  
# Define a rota /vendas para exibir todas as vendas registradas

def vendas():  
# Função executada quando essa rota é acessada

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login
    
    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True)  
    # Cria cursor que retorna resultados em formato de dicionário

    # Múltiplos JOINs para dados completos
    cursor.execute("""
        SELECT v.id, v.preco_venda, v.ganho, v.quantidade,
               c.nome AS cliente,
               e.produto AS produto,
               ve.nome AS vendedor
        FROM vendas v
        JOIN cliente c ON v.cliente_id = c.id
        JOIN estoque e ON v.estoque_id = e.id
        JOIN vendedores ve ON v.vendedor_id = ve.id
    """)
    # Consulta SQL que:
    # - Busca dados da tabela vendas (v)
    # - Junta com cliente (c) → pega nome do cliente
    # - Junta com estoque (e) → pega nome do produto
    # - Junta com vendedores (ve) → pega nome do vendedor
    # - Usa JOIN (INNER JOIN), ou seja, só traz registros completos

    dados = cursor.fetchall()  
    # Armazena todas as vendas em uma lista

    db.close()  
    # Fecha a conexão com o banco

    return render_template('vendas.html', vendas=dados)  
    # Envia os dados para o HTML
    # A variável "vendas" será usada para exibir na tabela




# =============== CADASTRAR VENDAS =====================
# Venda: seleciona cliente/produto/vendedor, atualiza estoque





@app.route('/cadastrar_venda', methods=['GET', 'POST'])  
# Define a rota para cadastrar uma venda
# Aceita GET (abrir formulário) e POST (salvar venda)

def cadastrar_venda():  
# Função executada ao acessar a rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco

    cursor = db.cursor(dictionary=True, buffered=True)  
    # Cursor em formato dicionário + buffered evita erro de leitura

    if request.method == 'POST':  
        # Se o formulário foi enviado

        vendedor_id = request.form['vendedor_id']  
        # ID do vendedor

        quantidade = int(request.form['quantidade'])  
        # Quantidade vendida (convertida para inteiro)

        cliente_id = request.form['cliente_id']  
        # ID do cliente

        estoque_id = request.form['estoque_id']  
        # ID do produto (estoque)

        # 🔍 BUSCAR PRODUTO (preços)
        cursor.execute("""
            SELECT preco, preco_fornecedor, fornecedor_id 
            FROM estoque WHERE id=%s
        """, (estoque_id,))
        # Busca dados do produto no estoque

        produto = cursor.fetchone()  
        # Armazena resultado

        if not produto:  
            # Se não encontrar produto

            db.close()  
            # Fecha conexão

            return "Erro: produto não encontrado!"  
            # Retorna erro

        preco_venda = produto['preco']  
        # Preço de venda do produto

        preco_fornecedor = produto['preco_fornecedor']  
        # Preço de custo

        fornecedor_id = produto['fornecedor_id']  
        # ID do fornecedor

        # 💰 CALCULAR GANHO (por unidade * qtd)
        ganho = (preco_venda - preco_fornecedor) * quantidade  
        # Calcula o lucro total da venda

        # 🔥 SALVAR NA TABELA CORRETA (vendas)
        cursor.execute("""
            INSERT INTO vendas
            (quantidade, fornecedor_id, estoque_id,
             preco_fornecedor, cliente_id, preco_venda,
             ganho, vendedor_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (quantidade, fornecedor_id, estoque_id,
              preco_fornecedor, cliente_id,
              preco_venda, ganho, vendedor_id))
        # Insere a venda completa no banco

        # 📉 ATUALIZAR ESTOQUE (subtrai quantidade vendida)
        cursor.execute("""
            UPDATE estoque SET quantidade = quantidade - %s
            WHERE id=%s
        """, (quantidade, estoque_id))
        # Diminui a quantidade do produto no estoque

        db.commit()  
        # Confirma todas as operações (insert + update)

        db.close()  
        # Fecha conexão

        return redirect('/vendas')  
        # Redireciona para a lista de vendas

    # 🔽 CARREGAR DADOS para selects
    cursor.execute("SELECT id, nome FROM cliente")  
    # Busca clientes

    clientes = cursor.fetchall()  
    # Lista de clientes

    cursor.execute("SELECT id, produto FROM estoque")  
    # Busca produtos do estoque

    produtos = cursor.fetchall()  
    # Lista de produtos

    cursor.execute("SELECT id, nome FROM vendedores")  
    # Busca vendedores

    vendedores = cursor.fetchall()  
    # Lista de vendedores

    db.close()  
    # Fecha conexão

    return render_template('cadastrar_venda.html',
                           clientes=clientes,
                           produtos=produtos,
                           vendedores=vendedores)
    # Envia os dados para o HTML:
    # - clientes → select
    # - produtos → select
    # - vendedores → select




# ================== EDITAR VENDA ======================
# Recalcula ganho e atualiza






@app.route('/editar_venda/<int:id>', methods=['GET','POST'])  
# Define a rota para editar uma venda, recebendo o ID pela URL
# Aceita GET (abrir formulário) e POST (salvar alterações)

def editar_venda(id):  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco

    cursor = db.cursor(dictionary=True)  
    # Cursor em formato dicionário (facilita uso no HTML)

    if request.method == 'POST':  
        # Se o formulário foi enviado

        vendedor_id = request.form['vendedor_id']  
        # ID do vendedor

        quantidade = int(request.form['quantidade'])  
        # Quantidade vendida

        cliente_id = request.form['cliente_id']  
        # ID do cliente

        estoque_id = request.form['estoque_id']  
        # ID do produto (estoque)

        # 🔍 BUSCAR NOVO PRODUTO
        cursor.execute("""
            SELECT preco, preco_fornecedor, fornecedor_id 
            FROM estoque WHERE id=%s
        """, (estoque_id,))
        # Busca os dados atualizados do produto

        produto = cursor.fetchone()  
        # Armazena resultado

        if not produto:  
            # Se não encontrar produto

            db.close()  
            # Fecha conexão

            return "Erro: produto não encontrado!"  
            # Retorna erro

        preco_venda = produto['preco']  
        # Preço de venda

        preco_fornecedor = produto['preco_fornecedor']  
        # Preço de custo

        fornecedor_id = produto['fornecedor_id']  
        # ID do fornecedor

        # 💰 RECALCULAR GANHO
        ganho = (preco_venda - preco_fornecedor) * quantidade  
        # Recalcula o lucro com base nos novos dados

        # 🔥 ATUALIZAR TUDO
        cursor.execute("""
            UPDATE vendas 
            SET vendedor_id=%s,
                quantidade=%s,
                cliente_id=%s,
                estoque_id=%s,
                fornecedor_id=%s,
                preco_fornecedor=%s,
                preco_venda=%s,
                ganho=%s
            WHERE id=%s
        """, (vendedor_id, quantidade, cliente_id, estoque_id,
              fornecedor_id, preco_fornecedor, preco_venda, ganho, id))
        # Atualiza todos os campos da venda

        db.commit()  
        # Confirma as alterações

        db.close()  
        # Fecha conexão

        return redirect(url_for('vendas'))  
        # Redireciona para a lista de vendas

    # 🔽 GET (carregar dados)
    cursor.execute("SELECT * FROM vendas WHERE id=%s", (id,))  
    # Busca a venda atual

    venda = cursor.fetchone()  
    # Armazena os dados da venda

    cursor.execute("SELECT id, nome FROM cliente")  
    # Busca clientes para o select

    clientes = cursor.fetchall()  
    # Lista de clientes

    cursor.execute("SELECT id, produto FROM estoque")  
    # Busca produtos

    produtos = cursor.fetchall()  
    # Lista de produtos

    cursor.execute("SELECT id, nome FROM vendedores")  
    # Busca vendedores

    vendedores = cursor.fetchall()  
    # Lista de vendedores

    db.close()  
    # Fecha conexão

    return render_template('editar_venda.html',
                           venda=venda,
                           clientes=clientes,
                           produtos=produtos,
                           vendedores=vendedores)  
    # Envia os dados para o HTML:
    # - venda → preencher formulário
    # - clientes, produtos, vendedores → selects





# ================ EXCLUIR VENDA ======================
# DELETE (sem restaurar estoque aqui)






@app.route('/excluir_venda/<int:id>')  
# Define a rota para excluir uma venda, recebendo o ID pela URL

def excluir_venda(id):  
# Função executada ao acessar essa rota

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver logado, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor()  
    # Cria cursor para executar comandos SQL

    cursor.execute("DELETE FROM vendas WHERE id=%s", (id,))  
    # Executa a exclusão da venda com base no ID

    db.commit()  
    # Confirma a exclusão no banco

    db.close()  
    # Fecha a conexão

    return redirect(url_for('vendas'))  
    # Redireciona para a lista de vendas





# ================= VENDEDOR =================
# Lista vendedores





@app.route('/vendedores')  
# Define a rota /vendedores, usada para exibir todos os vendedores cadastrados

def vendedores():  
# Função executada quando essa rota é acessada

    if 'usuario' not in session:  
        # Verifica se o usuário está logado
        return redirect(url_for('login'))  
        # Se não estiver, redireciona para login

    db = get_db()  
    # Abre conexão com o banco de dados

    cursor = db.cursor(dictionary=True)  
    # Cria cursor que retorna os dados em formato de dicionário

    cursor.execute("SELECT * FROM vendedores")  
    # Executa consulta para buscar todos os vendedores

    vendedores = cursor.fetchall()  
    # Armazena todos os vendedores em uma lista

    db.close()  
    # Fecha a conexão com o banco

    return render_template('vendedores.html', vendedores=vendedores)  
    # Envia os dados para o HTML
    # A variável "vendedores" será usada para exibir na tela




# =============== CADASTRAR VENDEDORES =====================
# CRUD vendedor simples





# ✅ CADASTRAR
@app.route('/cadastrar_vendedores', methods=['GET', 'POST'])
# Define a rota para cadastrar vendedores (aceita GET e POST)

def cadastrar_vendedores():
# Função que controla o cadastro

    if 'usuario' not in session:
        # Verifica se o usuário está logado
        return redirect(url_for('login'))
        # Se não estiver, manda para o login

    if request.method == 'POST':
        # Se o formulário foi enviado

        nome = request.form['nome']
        # Pega o nome digitado no formulário

        cpf = request.form['cpf']
        # Pega o CPF

        email = request.form['email']
        # Pega o email

        data_nascimento = request.form['data_nascimento']
        # Pega a data de nascimento

        db = get_db()
        # Abre conexão com o banco

        cursor = db.cursor()
        # Cria cursor para executar SQL

        cursor.execute("""
            INSERT INTO vendedores (nome, cpf, email, data_nascimento)
            VALUES (%s, %s, %s, %s)
        """, (nome, cpf, email, data_nascimento))
        # Insere os dados na tabela vendedores

        db.commit()
        # Confirma a inserção

        db.close()
        # Fecha o banco

        return redirect(url_for('vendedores'))
        # Volta para a lista de vendedores

    return render_template('cadastrar_vendedores.html')
    # Se for GET, apenas abre a página de cadastro






# ================= EDITAR VENDEDORES ==================




# ✅ EDITAR
@app.route('/editar_vendedores/<int:id>', methods=['GET', 'POST'])
# Rota para editar um vendedor específico (recebe o ID pela URL)

def editar_vendedores(id):  
# Função que controla a edição

    if 'usuario' not in session:
        # Verifica se o usuário está logado
        return redirect(url_for('login'))

    db = get_db()
    # Abre conexão com o banco

    cursor = db.cursor(dictionary=True)
    # Cursor em formato dicionário (facilita usar no HTML)

    if request.method == 'POST':
        # Se o formulário foi enviado

        nome = request.form['nome']
        cpf = request.form['cpf']
        email = request.form['email']
        data_nascimento = request.form['data_nascimento']
        # Pega todos os dados do formulário

        cursor.execute("""
            UPDATE vendedores 
            SET nome=%s, cpf=%s, email=%s, data_nascimento=%s
            WHERE id=%s
        """, (nome, cpf, email, data_nascimento, id))
        # Atualiza os dados no banco

        db.commit()
        # Confirma a alteração

        db.close()
        # Fecha o banco

        return redirect(url_for('vendedores'))
        # Volta para a lista

    cursor.execute("SELECT * FROM vendedores WHERE id=%s", (id,))
    # Busca os dados do vendedor para preencher o formulário

    vendedor = cursor.fetchone()  
    # Guarda os dados de um único vendedor

    db.close()
    # Fecha o banco

    return render_template('editar_vendedores.html', vendedor=vendedor)
    # Envia os dados para o HTML



# ================ EXCLUIR VENDEDORES ===================





# ✅ EXCLUIR
@app.route('/excluir_vendedores/<int:id>')
# Rota para excluir um vendedor pelo ID

def excluir_vendedores(id):
# Função executada ao acessar a rota

    if 'usuario' not in session:
        # Verifica se o usuário está logado
        return redirect(url_for('login'))
        # Se não estiver, manda para login
    
    db = get_db()
    # Conecta ao banco

    cursor = db.cursor()
    # Cria cursor SQL

    cursor.execute("DELETE FROM vendedores WHERE id=%s", (id,))
    # Exclui o vendedor com base no ID

    db.commit()
    # Confirma a exclusão

    db.close()
    # Fecha o banco

    return redirect(url_for('vendedores'))
    # Redireciona para a lista





#============= CAD. ADMIN.============================
# Nota: Esta rota usa tabela "usuarios" (possível duplicata com "login"? Preservado)






@app.route('/cadastrar_admin', methods=['GET', 'POST'])
# Rota para cadastrar novos administradores

def cadastrar_admin():

    # 🔒 precisa estar logado
    if 'usuario' not in session:
        return redirect(url_for('login'))

    # 🔒 só admin pode acessar
    if session.get('tipo') != 'admin':
        return "❌ Acesso negado! Apenas administradores."

    if request.method == 'POST':
        email = request.form['email']
        # Pega o email do formulário

        senha = generate_password_hash(request.form['senha'])
        # 🔥 Criptografa a senha (muito importante!)

        db = get_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO usuarios (email, senha, tipo)
            VALUES (%s, %s, 'admin')
        """, (email, senha))
        # Salva no banco como ADMIN

        db.commit()
        db.close()

        return redirect(url_for('index'))
        # Redireciona para a página inicial

    return render_template('cadastrar_admin.html')
    # Exibe o formulário




# ============ROTA APP.RUN ====================




# 🔥 AGORA SIM — SEMPRE POR ÚLTIMO
# if __name__ == '__main__': : Protege contra execução acidental em imports
if __name__ == '__main__':
    # app.run(debug=True) : Inicia servidor dev em localhost:5000 com debug ativado
    app.run(debug=True)
