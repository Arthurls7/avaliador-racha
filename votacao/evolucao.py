"""Evolução de cada um ao longo das semanas: o que o perfil e a coluna "Tendência" do ranking mostram.

A trajetória de uma pessoa tem um ponto por semana fechada em que ela teve nota (posição, média e quantas notas
recebeu, como ficou guardado no histórico) e, no fim, o ponto de agora (a semana em andamento), se ela tem nota.

Posição e média são separadas de propósito: a posição é pública, a média só aparece para a própria pessoa e
para o organizador. Por isso numeros_posicao() e numeros_media() são funções diferentes.
"""

from datetime import datetime

from .notas import formatar

PONTOS_NA_TENDENCIA = 8  # quantas semanas o mini gráfico do ranking mostra (as mais recentes)


def _dia(semana):
    return datetime.fromisoformat(semana["data"]).strftime("%d/%m") if semana.get("data") else ""


def trajetoria(pid, semanas, atual=None):
    """Os pontos da pessoa, do mais antigo para o mais novo.

    `semanas`: o histórico; `atual`: {"posicao", "total", "nota", "qtd"} da semana em andamento, ou None.
    Cada ponto: {"rotulo": "03/12" ou "Agora", "posicao", "total", "nota", "qtd", "fechada": True/False}.
    """
    pontos = []
    for semana in semanas:
        ranking = semana.get("ranking", [])
        for posicao, r in enumerate(ranking, start=1):
            if r.get("id") == pid:
                pontos.append({"rotulo": _dia(semana), "posicao": posicao, "total": len(ranking),
                               "nota": r.get("nota"), "qtd": r.get("qtd"), "fechada": True})
                break
    if atual:
        pontos.append({**atual, "rotulo": "Agora", "fechada": False})
    return pontos


def _quando(ponto):
    return "agora" if not ponto["fechada"] else f"semana de {ponto['rotulo']}"


def delta_posicao(subiu):
    """Quantas posições subiu (negativo = caiu), pronto para mostrar."""
    if subiu is None:
        return None
    if subiu > 0:
        return {"tipo": "bom", "texto": f"▲{subiu}"}
    if subiu < 0:
        return {"tipo": "ruim", "texto": f"▼{-subiu}"}
    return {"tipo": "igual", "texto": "="}


def delta_nota(diferenca):
    """Quanto a média mudou, pronto para mostrar (com sinal e vírgula)."""
    if diferenca is None:
        return None
    if abs(diferenca) < 0.005:
        return {"tipo": "igual", "texto": "="}
    return {"tipo": "bom" if diferenca > 0 else "ruim",
            "texto": ("▲ +" if diferenca > 0 else "▼ −") + formatar(abs(diferenca))}


def _melhor(pontos, chave):
    """O ponto com o melhor valor; no empate, o mais recente."""
    return max(reversed(pontos), key=chave) if pontos else None


def numeros_posicao(pontos):
    """Números públicos de melhoria: posição agora, contra a semana passada e a primeira, melhor e pódios."""
    fechadas = [p for p in pontos if p["fechada"]]
    atual = pontos[-1] if pontos and not pontos[-1]["fechada"] else None
    ultima = fechadas[-1] if fechadas else None
    melhor = _melhor(pontos, lambda p: -p["posicao"])
    return {
        "atual": atual,
        "vs_semana": delta_posicao(ultima["posicao"] - atual["posicao"]) if atual and ultima else None,
        "melhor": {**melhor, "quando": _quando(melhor)} if melhor else None,
        "podios": sum(1 for p in fechadas if p["posicao"] <= 3),
        "semanas": len(fechadas),
        "primeira": {**pontos[0], "quando": _quando(pontos[0])} if len(pontos) >= 2 else None,
        "vs_primeira": delta_posicao(pontos[0]["posicao"] - pontos[-1]["posicao"]) if len(pontos) >= 2 else None,
    }


def numeros_media(pontos):
    """Números privados de melhoria: a média agora, contra a semana passada e a primeira, e a melhor."""
    com_nota = [p for p in pontos if p.get("nota") is not None]
    fechadas = [p for p in com_nota if p["fechada"]]
    atual = com_nota[-1] if com_nota and not com_nota[-1]["fechada"] else None
    ultima = fechadas[-1] if fechadas else None
    melhor = _melhor(com_nota, lambda p: p["nota"])
    primeira = com_nota[0] if len(com_nota) >= 2 else None
    return {
        "atual": atual,
        "atual_fmt": formatar(atual["nota"]) if atual else None,
        "vs_semana": delta_nota(atual["nota"] - ultima["nota"]) if atual and ultima else None,
        "melhor": {**melhor, "quando": _quando(melhor), "nota_fmt": formatar(melhor["nota"])} if melhor else None,
        "primeira": {**primeira, "quando": _quando(primeira), "nota_fmt": formatar(primeira["nota"])} if primeira else None,
        "vs_primeira": delta_nota(com_nota[-1]["nota"] - primeira["nota"]) if primeira else None,
    }


def tendencia(pontos, largura=56, altura=22, margem=3):
    """Mini gráfico das últimas posições (quanto mais alto, melhor), ou None com menos de dois pontos.

    A altura usa a posição relativa (1º no alto, último embaixo), para comparar semanas com mais ou menos gente.
    Só leva posições: nada de média (o ranking é público).
    """
    pontos = pontos[-PONTOS_NA_TENDENCIA:]
    if len(pontos) < 2:
        return None
    passo = (largura - 2 * margem) / (len(pontos) - 1)

    def y(p):
        return margem + (p["posicao"] - 1) / max(p["total"] - 1, 1) * (altura - 2 * margem)

    coords = [(round(margem + i * passo, 1), round(y(p), 1)) for i, p in enumerate(pontos)]
    # tudo como texto: num template em português, um número 52.5 sairia "52,5" e quebraria o desenho
    return {
        "d": "M" + " L".join(f"{x},{y}" for x, y in coords),
        "x": f"{coords[-1][0]}", "y": f"{coords[-1][1]}",
        "rotulo": "Posições: " + ", ".join(f"{p['posicao']}º ({p['rotulo'].lower()})" for p in pontos),
    }
