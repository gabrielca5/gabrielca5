"""Desenha as contribuições do último ano em img/entregador.svg."""
import json
import os
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CORES = {
    "NONE": "#262C36",
    "FIRST_QUARTILE": "#0E5C45",
    "SECOND_QUARTILE": "#008F67",
    "THIRD_QUARTILE": "#00B884",
    "FOURTH_QUARTILE": "#7BE3C4",
}
CONSULTA = """query($u:String!){user(login:$u){contributionsCollection{
contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}"""


def busca(usuario, token):
    corpo = json.dumps({"query": CONSULTA, "variables": {"u": usuario}}).encode()
    pedido = urllib.request.Request(
        "https://api.github.com/graphql",
        corpo,
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(pedido, timeout=30) as r:
        dados = json.load(r)
    if dados.get("errors"):
        raise SystemExit(dados["errors"])
    colecao = dados["data"]["user"]["contributionsCollection"]
    return colecao["contributionCalendar"]["weeks"]


def desenha(semanas):
    passo = 800 / len(semanas)
    celulas = []
    for coluna, semana in enumerate(semanas):
        for dia in semana["contributionDays"]:
            nivel = dia["contributionLevel"]
            # o commit some quando a moto passa (88,9 px/s) e volta logo depois
            some = (
                ""
                if nivel == "NONE"
                else f' class="q" style="animation-delay:{(85 + coluna * passo) / 88.9:.2f}s"'
            )
            celulas.append(
                f'<rect x="{20 + coluna * passo:.1f}" y="{26 + dia["weekday"] * 15.1:.1f}" '
                f'width="12" height="12" fill="{CORES[nivel]}"{some}/>'
            )
    return "".join(celulas)


if __name__ == "__main__":
    modelo = (RAIZ / ".github/entregador/modelo.svg").read_text()
    semanas = busca(os.environ["USUARIO"], os.environ["GITHUB_TOKEN"])
    svg = modelo.replace("<!--CELULAS-->", desenha(semanas))
    (RAIZ / "img/entregador.svg").write_text(svg)
