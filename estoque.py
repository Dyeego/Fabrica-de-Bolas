import sqlite3

conn = sqlite3.connect("estoque.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS insumos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    quantidade INTEGER NOT NULL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    quantidade INTEGER NOT NULL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS receita (
    produto_id INTEGER NOT NULL,
    insumo_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    FOREIGN KEY (produto_id) REFERENCES produtos(id),
    FOREIGN KEY (insumo_id) REFERENCES insumos(id)
)
""")

cursor.execute("PRAGMA table_info(produtos)")
colunas = [c[1] for c in cursor.fetchall()]
if "quantidade" not in colunas:
    cursor.execute(
        "ALTER TABLE produtos ADD COLUMN quantidade INTEGER NOT NULL DEFAULT 0"
    )

conn.commit()


def cadastrar_insumo():
    nome = input("Nome do insumo: ").strip()
    quantidade = int(input("Quantidade inicial: "))
    try:
        cursor.execute(
            "INSERT INTO insumos (nome, quantidade) VALUES (?, ?)",
            (nome, quantidade),
        )
        conn.commit()
        print("Insumo cadastrado!")
    except sqlite3.IntegrityError:
        print("Esse insumo já existe.")


def listar_insumos():
    cursor.execute("SELECT nome, quantidade FROM insumos")
    linhas = cursor.fetchall()
    if not linhas:
        print("Nenhum insumo cadastrado.")
    for nome, quantidade in linhas:
        print(f"{nome}: {quantidade}")


def entrada_insumo():
    nome = input("Nome do insumo: ").strip()
    quantidade = int(input("Quantidade que entrou: "))
    cursor.execute(
        "UPDATE insumos SET quantidade = quantidade + ? WHERE nome = ?",
        (quantidade, nome),
    )
    if cursor.rowcount == 0:
        print("Insumo não encontrado.")
    else:
        conn.commit()
        print("Entrada registrada!")


def saida_insumo():
    nome = input("Nome do insumo: ").strip()
    quantidade = int(input("Quantidade que saiu: "))
    cursor.execute("SELECT quantidade FROM insumos WHERE nome = ?", (nome,))
    resultado = cursor.fetchone()
    if resultado is None:
        print("Insumo não encontrado.")
    elif resultado[0] < quantidade:
        print(f"Estoque insuficiente. Só tem {resultado[0]}.")
    else:
        cursor.execute(
            "UPDATE insumos SET quantidade = quantidade - ? WHERE nome = ?",
            (quantidade, nome),
        )
        conn.commit()
        print("Saída registrada!")

def cadastrar_produto():
    nome = input("Nome do produto: ").strip()
    try:
        cursor.execute("INSERT INTO produtos (nome) VALUES (?)", (nome,))
    except sqlite3.IntegrityError:
        print("Esse produto já existe.")
        return
    produto_id = cursor.lastrowid

    print("Agora informe a receita. Deixe o nome vazio para terminar.")
    while True:
        insumo = input("Nome do insumo: ").strip()
        if insumo == "":
            break
        cursor.execute("SELECT id FROM insumos WHERE nome = ?", (insumo,))
        linha = cursor.fetchone()
        if linha is None:
            print("Insumo não encontrado. Cadastre ele primeiro.")
            continue
        quantidade = int(input(f"Quantos de {insumo} cada unidade usa: "))
        cursor.execute(
            "INSERT INTO receita (produto_id, insumo_id, quantidade) VALUES (?, ?, ?)",
            (produto_id, linha[0], quantidade),
        )
    conn.commit()
    print("Produto cadastrado com a receita!")


def listar_produtos():
    cursor.execute("SELECT id, nome FROM produtos")
    produtos = cursor.fetchall()
    if not produtos:
        print("Nenhum produto cadastrado.")
    for produto_id, nome in produtos:
        print(f"\n{nome}:")
        cursor.execute(
            """SELECT insumos.nome, receita.quantidade
               FROM receita JOIN insumos ON insumos.id = receita.insumo_id
               WHERE receita.produto_id = ?""",
            (produto_id,),
        )
        for insumo, quantidade in cursor.fetchall():
            print(f"  - {insumo}: {quantidade}")


def fabricar_produto():
    nome = input("Nome do produto: ").strip()
    cursor.execute("SELECT id FROM produtos WHERE nome = ?", (nome,))
    produto = cursor.fetchone()
    if produto is None:
        print("Produto não encontrado.")
        return
    produto_id = produto[0]

    quantidade = int(input("Quantas unidades quer fabricar: "))
    if quantidade <= 0:
        print("A quantidade precisa ser maior que zero.")
        return

    cursor.execute(
        """SELECT insumos.id, insumos.nome, insumos.quantidade, receita.quantidade
           FROM receita JOIN insumos ON insumos.id = receita.insumo_id
           WHERE receita.produto_id = ?""",
        (produto_id,),
    )
    itens = cursor.fetchall()
    if not itens:
        print("Esse produto não tem receita cadastrada.")
        return

    faltando = []
    for insumo_id, insumo, estoque, por_unidade in itens:
        precisa = por_unidade * quantidade
        if estoque < precisa:
            faltando.append(f"{insumo}: precisa de {precisa}, tem {estoque}")

    if faltando:
        print("Não dá pra fabricar. Falta insumo:")
        for linha in faltando:
            print(f"  - {linha}")
        return

    for insumo_id, insumo, estoque, por_unidade in itens:
        cursor.execute(
            "UPDATE insumos SET quantidade = quantidade - ? WHERE id = ?",
            (por_unidade * quantidade, insumo_id),
        )
    cursor.execute(
        "UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?",
        (quantidade, produto_id),
        )
    conn.commit()
    print(f"{quantidade} unidade(s) de {nome} fabricada(s)! Estoque atualizado.")

def listar_estoque_produtos():
    cursor.execute("SELECT nome, quantidade FROM produtos")
    linhas = cursor.fetchall()
    if not linhas:
        print("Nenhum produto cadastrado.")
    for nome, quantidade in linhas:
        print(f"{nome}: {quantidade} em estoque")

def menu():
    while True:
        print("\n--- Estoque da Fábrica de Bolas ---")
        print("1 - Cadastrar insumo")
        print("2 - Listar insumos")
        print("3 - Registrar entrada de insumo")
        print("4 - Registrar saída de insumo")
        print("5 - Cadastrar produto")
        print("6 - Listar produtos")
        print("7 - Fabricar produto")
        print("8 - Ver estoque de produtos acabados")
        print("0 - Sair")
        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_insumo()
        elif opcao == "2":
            listar_insumos()
        elif opcao == "3":
            entrada_insumo()
        elif opcao == "4":
            saida_insumo()
        elif opcao == "5":
            cadastrar_produto()
        elif opcao == "6":
            listar_produtos()
        elif opcao == "7":
            fabricar_produto()
        elif opcao == "8":
            listar_estoque_produtos()
        elif opcao == "0":
            print("Volte sempre!")
            break
        else:
            print("Opção inválida.")


menu()
conn.close()