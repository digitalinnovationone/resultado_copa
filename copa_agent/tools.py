# -*- coding: utf-8 -*-
"""
Tools do agente ADK.

Cada funcao aqui vira uma ferramenta que o LLM pode chamar. A docstring e a
assinatura sao lidas pelo ADK para montar o schema da tool -- por isso elas
sao descritivas e tipadas.

Modo de acesso ao modelo (configuravel por variavel de ambiente COPA_MODE):
  - "http"  (default): chama a API FastAPI em COPA_API_URL.
  - "local": importa copa_core diretamente, sem precisar da API no ar.
"""
import os
import sys
import requests

COPA_MODE = os.getenv("COPA_MODE", "http").lower()
COPA_API_URL = os.getenv("COPA_API_URL", "http://localhost:8000")

# para o modo local conseguir importar copa_core (pasta pai)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _local():
    import copa_core as core
    if not hasattr(_local, "_m"):
        _local._m = core.carregar_modelo()
    return core, _local._m


def prever_resultado(time_casa: str, time_fora: str, campo_neutro: bool = True) -> dict:
    """Calcula a probabilidade de vitoria, empate e derrota em um jogo entre duas selecoes.

    Use esta ferramenta sempre que o usuario perguntar quem tem mais chance de
    vencer um confronto, a probabilidade de um resultado, ou o placar provavel.

    Args:
        time_casa: Nome da selecao mandante em ingles, ex: "Mexico", "Brazil".
        time_fora: Nome da selecao visitante em ingles, ex: "South Africa".
        campo_neutro: True para jogo em sede neutra (padrao em Copa do Mundo).

    Returns:
        Dicionario com prob_vitoria_casa, prob_empate, prob_vitoria_fora,
        gols_esperados_casa, gols_esperados_fora e placar_mais_provavel.
    """
    if COPA_MODE == "local":
        core, modelo = _local()
        try:
            return core.prever_jogo(modelo, time_casa, time_fora, campo_neutro=campo_neutro)
        except ValueError as e:
            return {"erro": str(e)}
    # modo HTTP
    try:
        r = requests.get(
            f"{COPA_API_URL}/prever",
            params={"casa": time_casa, "fora": time_fora, "campo_neutro": campo_neutro},
            timeout=10,
        )
        if r.status_code == 404:
            return {"erro": r.json().get("detail", "selecao nao encontrada")}
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        return {"erro": f"falha ao chamar a API ({COPA_API_URL}): {e}"}


def listar_selecoes(busca: str = "") -> dict:
    """Lista as selecoes disponiveis no modelo, opcionalmente filtrando por nome.

    Util para descobrir o nome exato (em ingles) de uma selecao antes de prever,
    ex: busca="kor" retorna "South Korea".

    Args:
        busca: Substring para filtrar nomes (case-insensitive). Vazio = todas.

    Returns:
        Dicionario com total e lista de times.
    """
    if COPA_MODE == "local":
        core, modelo = _local()
        nomes = core.listar_times(modelo)
        if busca:
            nomes = [t for t in nomes if busca.lower() in t.lower()]
        return {"total": len(nomes), "times": nomes}
    try:
        r = requests.get(f"{COPA_API_URL}/times", params={"busca": busca}, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        return {"erro": f"falha ao chamar a API ({COPA_API_URL}): {e}"}
