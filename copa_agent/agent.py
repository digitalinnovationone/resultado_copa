# -*- coding: utf-8 -*-
"""
Agente ADK (Google Agent Development Kit) do Projeto da Copa.

Expõe um agente Gemini com duas tools (prever_resultado, listar_selecoes) que
consultam o modelo estatistico via API REST (ou localmente).

Rodar:
    export GOOGLE_API_KEY=...      # sua chave Gemini
    adk web        # interface web, escolha o agente "copa_agent"
    # ou
    adk run copa_agent
"""
import os
from google.adk.agents import Agent
from .tools import prever_resultado, listar_selecoes

MODELO_LLM = os.getenv("COPA_LLM", "gemini-2.0-flash")

root_agent = Agent(
    name="copa_agent",
    model=MODELO_LLM,
    description="Analista da Copa: estima probabilidades de resultado entre selecoes.",
    instruction=(
        "Voce e um analista esportivo especializado na Copa do Mundo. "
        "Quando o usuario perguntar sobre as chances de um confronto, use a tool "
        "prever_resultado para obter as probabilidades do modelo estatistico. "
        "Os nomes das selecoes no modelo estao em INGLES (ex: 'Brazil', 'Mexico', "
        "'South Africa'). Se o usuario usar portugues ou o nome nao for encontrado, "
        "use listar_selecoes para achar o nome correto e tente de novo, caso não encontrar traduza o nome para ingles. "
        "Sempre apresente as tres probabilidades (vitoria mandante, empate, vitoria "
        "visitante) em porcentagem, o placar mais provavel, e um comentario curto "
        "interpretando o favoritismo. Lembre que em Copa os jogos sao em campo neutro."
        "Utilize uma linguem divertida e acessivel, Ex. Se der resultado X é zebra quando o time tiver menos de 10% de chances de vencer"
    ),
    tools=[prever_resultado, listar_selecoes],
)
