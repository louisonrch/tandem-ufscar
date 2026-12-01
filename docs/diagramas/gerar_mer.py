"""Gera o MER (notação de Chen / Heuser) em Graphviz.
Uso: python gerar_mer.py && neato -n2 -Tsvg mer.dot -o mer.svg && neato -n2 -Tpng -Gdpi=150 mer.dot -o mer.png
"""
I = 72  # pontos por polegada

entidades = {
    "ESTUDANTE": (2.5, 6.0), "IDIOMA": (11.5, 6.0), "DISPONIBILIDADE": (-2.6, 6.0),
    "ENCONTRO": (2.5, 1.6),
}
relacionamentos = {
    "POSSUI": (7.0, 6.0), "INFORMA": (0.0, 6.0), "PARTICIPA": (2.5, 3.8),
}
ligacoes = [  # (entidade, relacionamento, cardinalidade junto à entidade, deslocamento do rótulo)
    ("ESTUDANTE", "POSSUI", "(0,N)", (0.95, 0.2)), ("IDIOMA", "POSSUI", "(0,N)", (-0.95, 0.2)),
    ("DISPONIBILIDADE", "INFORMA", "(0,N)", (1.12, 0.3)), ("ESTUDANTE", "INFORMA", "(1,1)", (-0.9, 0.2)),
    ("ESTUDANTE", "PARTICIPA", "(2,N)", (0.45, -0.55)), ("ENCONTRO", "PARTICIPA", "(0,N)", (0.45, 0.55)),
]
atributos = {  # nome: (dono, x, y, chave?)
    "id_estudante": ("ESTUDANTE", 1.0, 7.8, True), "nome": ("ESTUDANTE", 2.5, 8.2, False),
    "email": ("ESTUDANTE", 4.0, 7.8, False), "curso": ("ESTUDANTE", 4.6, 7.0, False),
    "objetivo": ("POSSUI", 6.3, 7.4, False), "nivel": ("POSSUI", 7.7, 7.4, False),
    "id_idioma": ("IDIOMA", 10.8, 7.5, True), "nome ": ("IDIOMA", 12.3, 7.5, False),
    "id_disponibilidade": ("DISPONIBILIDADE", -3.4, 7.7, True), "dia_semana": ("DISPONIBILIDADE", -1.8, 7.7, False),
    "hora_inicio": ("DISPONIBILIDADE", -3.6, 4.4, False), "hora_fim": ("DISPONIBILIDADE", -2.0, 4.4, False),
    "id_encontro": ("ENCONTRO", 0.0, 2.1, True), "data_hora": ("ENCONTRO", 0.0, 1.1, False),
    "duracao_min": ("ENCONTRO", 5.0, 2.1, False), "local": ("ENCONTRO", 5.0, 1.1, False),
}


def p(x, y):
    return f'"{x * I:.0f},{y * I:.0f}!"'


linhas = ['graph MER {', '  graph [splines=line, outputorder=edgesfirst, bgcolor=white, pad=0.3];',
          '  node [fontname="Helvetica", fontsize=13];', '  edge [color="#333333"];']
for nome, (x, y) in entidades.items():
    linhas.append(f'  "{nome}" [shape=box, style="filled", fillcolor="#dbe8f5", color="#1f4e79", '
                  f'penwidth=1.6, fontname="Helvetica-Bold", pos={p(x, y)}, width=1.9, height=0.6];')
for nome, (x, y) in relacionamentos.items():
    rotulo = nome.replace("_", " ")
    linhas.append(f'  "{nome}" [shape=diamond, style="filled", fillcolor="#fff2cc", color="#b8860b", '
                  f'label="{rotulo}", pos={p(x, y)}, width=1.9, height=0.9, fontsize=12];')
for i, (dono, x, y, chave) in enumerate(atributos.values()):
    nome = list(atributos)[i].strip()
    rotulo = f"<<U>{nome}</U>>" if chave else f'"{nome}"'
    estilo = 'style="filled", fillcolor="#e8f0f8"' if chave else 'style="filled", fillcolor="white"'
    linhas.append(f'  "a{i}" [shape=ellipse, {estilo}, label={rotulo}, pos={p(x, y)}, fontsize=11, '
                  f'height=0.38, margin="0.05,0.02"];')
    linhas.append(f'  "a{i}" -- "{dono}" [color="#888888"];')
for j, (ent, rel, card, (dx, dy)) in enumerate(ligacoes):
    x, y = entidades[ent]
    linhas.append(f'  "{ent}" -- "{rel}" [penwidth=1.4];')
    linhas.append(f'  "c{j}" [shape=plaintext, label="{card}", fontname="Helvetica-Bold", fontsize=12, '
                  f'fontcolor="#b3261e", pos={p(x + dx, y + dy)}];')
linhas.append('}')
open("mer.dot", "w", encoding="utf-8").write("\n".join(linhas))
print("mer.dot gerado")
