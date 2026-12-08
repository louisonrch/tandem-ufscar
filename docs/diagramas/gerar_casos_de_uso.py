"""Gera o Diagrama de Casos de Uso (UML) em SVG. Uso: python gerar_casos_de_uso.py"""
import math

W, H = 640, 560
RX, RY = 130, 28
casos = {  # id: (texto, x, y)
    "UC01": ("UC01 Buscar parceiro|(nome + idioma desejado)", 400, 85),
    "UC02": ("UC02 Cadastrar estudante", 400, 155),
    "UC03": ("UC03 Adicionar idioma|(aprender/ensinar + nível)", 400, 225),
    "UC04": ("UC04 Adicionar|horário livre", 400, 295),
    "UC05": ("UC05 Marcar encontro", 400, 365),
    "UC06": ("UC06 Listar estudantes", 400, 435),
    "UC07": ("UC07 Listar encontros", 400, 505),
}
atores = {"Estudante": (85, 300)}
associacoes = [("Estudante", c) for c in casos]
dependencias = []


def borda_elipse(cx, cy, tx, ty):
    ang = math.atan2(ty - cy, tx - cx)
    t = math.atan2(RX * math.sin(ang), RY * math.cos(ang))
    return cx + RX * math.cos(t), cy + RY * math.sin(t)


s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
     'font-family="Helvetica, Arial, sans-serif">',
     '<defs><marker id="seta" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" '
     'orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="#333" stroke-width="1.5"/></marker></defs>',
     '<rect width="100%" height="100%" fill="white"/>',
     '<rect x="220" y="25" width="360" height="520" rx="8" fill="#fafcff" stroke="#1f4e79" stroke-width="1.6"/>',
     '<text x="400" y="48" text-anchor="middle" font-size="15" font-weight="bold" fill="#1f4e79">'
     'Sistema Tandem UFSCar</text>']

# associações ator–caso de uso
for ator, uc in associacoes:
    ax, ay = atores[ator]
    _, cx, cy = casos[uc]
    ox = ax + (22 if cx > ax else -22)
    ex, ey = (cx - RX if cx > ax else cx + RX), cy  # extremidade lateral da elipse (evita cruzamentos)
    s.append(f'<line x1="{ox}" y1="{ay - 5}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#333" stroke-width="1.2"/>')

# include / extend
for orig, dest, rot in dependencias:
    _, x1, y1 = casos[orig]
    _, x2, y2 = casos[dest]
    a = borda_elipse(x1, y1, x2, y2)
    b = borda_elipse(x2, y2, x1, y1)
    s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#333" '
             'stroke-width="1.2" stroke-dasharray="6,4" marker-end="url(#seta)"/>')
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx = 0 if abs(x1 - x2) > 5 else 34
    s.append(f'<text x="{mx + dx:.1f}" y="{my - 6:.1f}" text-anchor="middle" font-size="12" '
             f'fill="#b3261e">{rot}</text>')

for uc, (texto, x, y) in casos.items():
    s.append(f'<ellipse cx="{x}" cy="{y}" rx="{RX}" ry="{RY}" fill="#fff2cc" stroke="#b8860b" stroke-width="1.4"/>')
    linhas = texto.split("|")
    y0 = y - (len(linhas) - 1) * 8 + 4
    for i, l in enumerate(linhas):
        s.append(f'<text x="{x}" y="{y0 + i * 16}" text-anchor="middle" font-size="13">{l}</text>')

for nome, (x, y) in atores.items():
    s.append(f'<g stroke="#1d2329" stroke-width="2" fill="none">'
             f'<circle cx="{x}" cy="{y - 38}" r="11"/>'
             f'<line x1="{x}" y1="{y - 27}" x2="{x}" y2="{y + 5}"/>'
             f'<line x1="{x - 18}" y1="{y - 15}" x2="{x + 18}" y2="{y - 15}"/>'
             f'<line x1="{x}" y1="{y + 5}" x2="{x - 14}" y2="{y + 28}"/>'
             f'<line x1="{x}" y1="{y + 5}" x2="{x + 14}" y2="{y + 28}"/></g>'
             f'<text x="{x}" y="{y + 48}" text-anchor="middle" font-size="14" font-weight="bold">{nome}</text>')
s.append("</svg>")
open("casos_de_uso.svg", "w", encoding="utf-8").write("\n".join(s))
print("casos_de_uso.svg gerado")
