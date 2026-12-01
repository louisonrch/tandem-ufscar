"""
Tandem UFSCar - programa de terminal ligado ao PostgreSQL.

Permite cadastrar estudantes, seus idiomas e horários, buscar um parceiro
para aprender um idioma e marcar encontros. Todos os dados ficam no banco.

Execução:  python tandem.py
"""
import os
import unicodedata
from datetime import datetime

import psycopg

DIAS = {1: "Segunda", 2: "Terça", 3: "Quarta", 4: "Quinta", 5: "Sexta", 6: "Sábado", 7: "Domingo"}
NIVEIS = ["A1", "A2", "B1", "B2", "C1", "C2", "NATIVO"]


# ----------------------------------------------------------------------
# Conexão com o banco (dados lidos de variáveis de ambiente)
# ----------------------------------------------------------------------
def conectar():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "tandem"),
        user=os.getenv("DB_USER", "tandem"),
        password=os.getenv("DB_PASSWORD", "tandem123"),
    )


# ----------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------
def sem_acento(texto):
    """'Francês' -> 'frances' (para aceitar o idioma digitado com ou sem acento)."""
    texto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def perguntar(pergunta, obrigatorio=True):
    while True:
        resposta = input(pergunta).strip()
        if resposta or not obrigatorio:
            return resposta
        print("  Campo obrigatório.")


def horario(h):
    return h.strftime("%H:%M")


def encontrar_estudante(conn, nome):
    """Procura um estudante pelo nome (ou parte dele). Devolve (id, nome) ou None.
    Primeiro procura nomes que COMEÇAM com o texto digitado ('Ana' -> 'Ana Souza');
    se não achar nenhum, procura nomes que CONTÊM o texto."""
    todos = conn.execute("SELECT id_estudante, nome FROM estudante ORDER BY nome").fetchall()
    busca = sem_acento(nome)  # 'Zoe' encontra 'Zoë'
    linhas = [e for e in todos if sem_acento(e[1]).startswith(busca)]
    if not linhas:
        linhas = [e for e in todos if busca in sem_acento(e[1])]
    if not linhas:
        return None
    if len(linhas) == 1:
        return linhas[0]
    print("  Encontrei mais de um estudante:")
    for i, (_, nome_est) in enumerate(linhas, start=1):
        print(f"   {i} - {nome_est}")
    while True:
        escolha = perguntar("  Número do estudante: ")
        if escolha.isdigit() and 1 <= int(escolha) <= len(linhas):
            return linhas[int(escolha) - 1]


def encontrar_idioma(conn, nome):
    """Procura um idioma pelo nome, com ou sem acento. Devolve (id, nome) ou None."""
    for id_idioma, nome_idioma in conn.execute("SELECT id_idioma, nome FROM idioma"):
        if sem_acento(nome_idioma) == sem_acento(nome):
            return id_idioma, nome_idioma
    return None


def listar_idiomas(conn):
    nomes = [n for (n,) in conn.execute("SELECT nome FROM idioma ORDER BY nome")]
    return ", ".join(nomes)


def disponibilidades(conn, id_estudante):
    return conn.execute(
        "SELECT dia_semana, hora_inicio, hora_fim FROM disponibilidade "
        "WHERE id_estudante = %s ORDER BY dia_semana, hora_inicio",
        (id_estudante,),
    ).fetchall()


# ----------------------------------------------------------------------
# 1) Buscar parceiro
# ----------------------------------------------------------------------
def buscar_parceiro(conn):
    print("\n--- BUSCAR PARCEIRO ---")
    nome = perguntar("Seu nome: ")
    idioma_txt = perguntar("Idioma que você quer aprender: ")

    idioma = encontrar_idioma(conn, idioma_txt)
    if idioma is None:
        print(f"  Idioma não encontrado. Idiomas disponíveis: {listar_idiomas(conn)}")
        return
    id_idioma, nome_idioma = idioma

    eu = encontrar_estudante(conn, nome)
    id_eu = eu[0] if eu else 0
    if eu is None:
        print(f"  ({nome} ainda não está cadastrado(a); mostrando todos que ensinam {nome_idioma}.)")

    # Quem ENSINA o idioma pedido (sem contar a própria pessoa)
    parceiros = conn.execute(
        """
        SELECT e.id_estudante, e.nome, e.email, e.curso, ei.nivel
          FROM estudante e
          JOIN estudante_idioma ei ON ei.id_estudante = e.id_estudante
         WHERE ei.id_idioma = %s
           AND ei.objetivo = 'ENSINAR'
           AND e.id_estudante <> %s
         ORDER BY e.nome
        """,
        (id_idioma, id_eu),
    ).fetchall()

    if not parceiros:
        print(f"  Ninguém ensina {nome_idioma} por enquanto.")
        return

    print(f"\n  {len(parceiros)} pessoa(s) pode(m) te ensinar {nome_idioma}:")
    meus_horarios = disponibilidades(conn, id_eu)
    for id_parc, nome_parc, email, curso, nivel in parceiros:
        print(f"\n  > {nome_parc}  ({curso})")
        print(f"    E-mail : {email}")
        print(f"    Nível em {nome_idioma}: {nivel}")

        # Troca recíproca: o parceiro quer aprender um idioma que eu ensino?
        troca = conn.execute(
            """
            SELECT i.nome
              FROM estudante_idioma p
              JOIN estudante_idioma eu ON eu.id_idioma = p.id_idioma
              JOIN idioma i ON i.id_idioma = p.id_idioma
             WHERE p.id_estudante = %s AND p.objetivo = 'APRENDER'
               AND eu.id_estudante = %s AND eu.objetivo = 'ENSINAR'
            """,
            (id_parc, id_eu),
        ).fetchall()
        if troca:
            print(f"    Troca perfeita: quer aprender {', '.join(t for (t,) in troca)} com você!")

        horarios_parc = disponibilidades(conn, id_parc)
        if horarios_parc:
            texto = ", ".join(f"{DIAS[d]} {horario(i)}-{horario(f)}" for d, i, f in horarios_parc)
            print(f"    Disponível: {texto}")

        # Horários em comum (mesmo dia e intervalos que se cruzam)
        comuns = []
        for d1, i1, f1 in meus_horarios:
            for d2, i2, f2 in horarios_parc:
                inicio, fim = max(i1, i2), min(f1, f2)
                if d1 == d2 and inicio < fim:
                    comuns.append(f"{DIAS[d1]} {horario(inicio)}-{horario(fim)}")
        if comuns:
            print(f"    Horário em comum com você: {', '.join(comuns)}")


# ----------------------------------------------------------------------
# 2) Cadastrar estudante
# ----------------------------------------------------------------------
def cadastrar_estudante(conn):
    print("\n--- CADASTRAR ESTUDANTE ---")
    nome = perguntar("Nome completo: ")
    email = perguntar("E-mail: ").lower()
    curso = perguntar("Curso: ")
    try:
        with conn.transaction():
            (novo_id,) = conn.execute(
                "INSERT INTO estudante (nome, email, curso) VALUES (%s, %s, %s) RETURNING id_estudante",
                (nome, email, curso),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        print("  Erro: já existe um estudante com este e-mail.")
        return
    print(f"  Estudante cadastrado com o número {novo_id}.")

    while perguntar("Adicionar um idioma para este estudante? (s/n): ").lower() == "s":
        adicionar_idioma(conn, (novo_id, nome))
    while perguntar("Adicionar um horário livre? (s/n): ").lower() == "s":
        adicionar_disponibilidade(conn, (novo_id, nome))


# ----------------------------------------------------------------------
# 3) Adicionar idioma a um estudante
# ----------------------------------------------------------------------
def adicionar_idioma(conn, estudante=None):
    if estudante is None:
        print("\n--- ADICIONAR IDIOMA ---")
        estudante = encontrar_estudante(conn, perguntar("Nome do estudante: "))
        if estudante is None:
            print("  Estudante não encontrado.")
            return
    id_est, nome_est = estudante

    idioma = encontrar_idioma(conn, perguntar(f"  Idioma ({listar_idiomas(conn)}): "))
    if idioma is None:
        print("  Idioma não encontrado.")
        return
    objetivo = perguntar("  Quer APRENDER ou ENSINAR? (a/e): ").lower()
    objetivo = "ENSINAR" if objetivo.startswith("e") else "APRENDER"
    nivel = perguntar(f"  Nível ({', '.join(NIVEIS)}): ").upper()

    try:
        with conn.transaction():
            conn.execute(
                "INSERT INTO estudante_idioma (id_estudante, id_idioma, objetivo, nivel) "
                "VALUES (%s, %s, %s, %s)",
                (id_est, idioma[0], objetivo, nivel),
            )
        print(f"  {idioma[1]} ({objetivo}, {nivel}) adicionado para {nome_est}.")
    except psycopg.errors.UniqueViolation:
        print("  Erro: este idioma já está cadastrado para este estudante.")
    except psycopg.errors.CheckViolation:
        print(f"  Erro: nível inválido. Use um destes: {', '.join(NIVEIS)}.")


# ----------------------------------------------------------------------
# 4) Adicionar disponibilidade
# ----------------------------------------------------------------------
def adicionar_disponibilidade(conn, estudante=None):
    if estudante is None:
        print("\n--- ADICIONAR HORÁRIO LIVRE ---")
        estudante = encontrar_estudante(conn, perguntar("Nome do estudante: "))
        if estudante is None:
            print("  Estudante não encontrado.")
            return
    print("  Dias: " + ", ".join(f"{n}={d}" for n, d in DIAS.items()))
    dia = perguntar("  Dia (1 a 7): ")
    inicio = perguntar("  Hora de início (HH:MM): ")
    fim = perguntar("  Hora de fim (HH:MM): ")
    try:
        with conn.transaction():
            conn.execute(
                "INSERT INTO disponibilidade (id_estudante, dia_semana, hora_inicio, hora_fim) "
                "VALUES (%s, %s, %s, %s)",
                (estudante[0], dia, inicio, fim),
            )
        print("  Horário adicionado.")
    except psycopg.errors.CheckViolation:
        print("  Erro: o dia deve ser de 1 a 7 e o fim deve ser depois do início.")
    except psycopg.errors.DataError:
        print("  Erro: use números para o dia e o formato HH:MM para as horas.")


# ----------------------------------------------------------------------
# 5) Marcar encontro
# ----------------------------------------------------------------------
def marcar_encontro(conn):
    print("\n--- MARCAR ENCONTRO ---")
    try:
        data_hora = datetime.strptime(
            perguntar("Data (DD/MM/AAAA): ") + " " + perguntar("Hora (HH:MM): "), "%d/%m/%Y %H:%M"
        )
    except ValueError:
        print("  Erro: data ou hora em formato inválido.")
        return
    duracao = perguntar("Duração em minutos (15 a 240): ")
    if not duracao.isdigit() or not 15 <= int(duracao) <= 240:
        print("  Erro: a duração deve ser um número entre 15 e 240 minutos.")
        return
    local = perguntar("Local: ")

    participantes = []
    print("Participantes (deixe em branco para terminar):")
    while True:
        nome = perguntar(f"  Participante {len(participantes) + 1}: ", obrigatorio=False)
        if not nome:
            if len(participantes) >= 2:
                break
            print("  Um encontro precisa de pelo menos 2 participantes.")
            continue
        estudante = encontrar_estudante(conn, nome)
        if estudante is None:
            print("  Estudante não encontrado.")
        elif estudante in participantes:
            print("  Este estudante já foi incluído.")
        else:
            participantes.append(estudante)

    try:
        # Encontro e participantes são gravados juntos (tudo ou nada)
        with conn.transaction():
            (id_enc,) = conn.execute(
                "INSERT INTO encontro (data_hora, duracao_min, local) VALUES (%s, %s, %s) RETURNING id_encontro",
                (data_hora, duracao, local),
            ).fetchone()
            for id_est, _ in participantes:
                conn.execute(
                    "INSERT INTO participacao (id_encontro, id_estudante) VALUES (%s, %s)", (id_enc, id_est)
                )
        print(f"  Encontro nº {id_enc} marcado com {', '.join(n for _, n in participantes)}.")
    except (psycopg.errors.CheckViolation, psycopg.errors.InvalidTextRepresentation):
        print("  Erro: a duração deve ser um número entre 15 e 240 minutos.")
        

# ----------------------------------------------------------------------
# 6) e 7) Listagens
# ----------------------------------------------------------------------
def listar_estudantes(conn):
    print("\n--- ESTUDANTES ---")
    linhas = conn.execute(
        """
        SELECT e.nome, e.curso,
               string_agg(i.nome || ' (' || ei.nivel || ')', ', ' ORDER BY i.nome)
                   FILTER (WHERE ei.objetivo = 'ENSINAR')  AS ensina,
               string_agg(i.nome || ' (' || ei.nivel || ')', ', ' ORDER BY i.nome)
                   FILTER (WHERE ei.objetivo = 'APRENDER') AS aprende
          FROM estudante e
          LEFT JOIN estudante_idioma ei ON ei.id_estudante = e.id_estudante
          LEFT JOIN idioma i ON i.id_idioma = ei.id_idioma
         GROUP BY e.id_estudante
         ORDER BY e.nome
        """
    ).fetchall()
    for nome, curso, ensina, aprende in linhas:
        print(f"  {nome} ({curso})")
        print(f"     ensina: {ensina or '-'}   |   aprende: {aprende or '-'}")


def listar_encontros(conn):
    print("\n--- ENCONTROS ---")
    linhas = conn.execute(
        """
        SELECT en.id_encontro, en.data_hora, en.duracao_min, en.local,
               string_agg(e.nome, ', ' ORDER BY e.nome)
          FROM encontro en
          JOIN participacao p ON p.id_encontro = en.id_encontro
          JOIN estudante e ON e.id_estudante = p.id_estudante
         GROUP BY en.id_encontro
         ORDER BY en.data_hora
        """
    ).fetchall()
    if not linhas:
        print("  Nenhum encontro marcado.")
    for id_enc, data_hora, duracao, local, nomes in linhas:
        print(f"  nº {id_enc} | {data_hora:%d/%m/%Y %H:%M} | {duracao} min | {local}")
        print(f"         participantes: {nomes}")


# ----------------------------------------------------------------------
# Menu principal
# ----------------------------------------------------------------------
MENU = {
    "1": ("Buscar parceiro para aprender um idioma", buscar_parceiro),
    "2": ("Cadastrar estudante", cadastrar_estudante),
    "3": ("Adicionar idioma a um estudante", adicionar_idioma),
    "4": ("Adicionar horário livre", adicionar_disponibilidade),
    "5": ("Marcar encontro", marcar_encontro),
    "6": ("Listar estudantes", listar_estudantes),
    "7": ("Listar encontros", listar_encontros),
}

def main():
    try:
        conn = conectar()
    except psycopg.OperationalError as erro:
        print("Não foi possível conectar ao PostgreSQL. Verifique se o banco está rodando.")
        print(erro)
        return
    conn.autocommit = True  # cada operação é gravada imediatamente

    with conn:
        while True:
            print("\n========== TANDEM UFSCar ==========")
            for chave, (texto, _) in MENU.items():
                print(f" {chave} - {texto}")
            print(" 0 - Sair")
            opcao = input("Escolha uma opção: ").strip()
            if opcao == "0":
                print("Até logo!")
                break
            if opcao in MENU:
                MENU[opcao][1](conn)
            else:
                print("Opção inválida.")


if __name__ == "__main__":
    main()
