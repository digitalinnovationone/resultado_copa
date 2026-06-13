# -*- coding: utf-8 -*-
"""
API REST do Projeto da Copa (FastAPI).

Carrega o modelo Poisson/Dixon-Coles cacheado (modelo.pkl) na inicializacao e
expoe endpoints para consultar a probabilidade de vencedor de um confronto.

Rodar:
    uvicorn api:app --reload --port 8000
Docs interativas: http://localhost:8000/docs
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import copa_core as core

ESTADO = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # carrega (ou treina) o modelo uma unica vez ao subir a API
    ESTADO["modelo"] = core.carregar_modelo()
    yield
    ESTADO.clear()


app = FastAPI(
    title="Projeto da Copa - API de previsao",
    description="Probabilidade de vencedor via Poisson/Dixon-Coles.",
    version="1.0.0",
    lifespan=lifespan,
)


class Previsao(BaseModel):
    casa: str
    fora: str
    campo_neutro: bool
    prob_vitoria_casa: float = Field(..., description="P(mandante vence)")
    prob_empate: float
    prob_vitoria_fora: float = Field(..., description="P(visitante vence)")
    gols_esperados_casa: float
    gols_esperados_fora: float
    placar_mais_provavel: str


@app.get("/health")
def health():
    m = ESTADO.get("modelo")
    return {
        "status": "ok" if m else "carregando",
        "n_selecoes": len(m["times"]) if m else 0,
        "n_jogos_treino": m["n_jogos"] if m else 0,
        "treinado_ate": m["treinado_ate"] if m else None,
    }


@app.get("/times", summary="Lista as selecoes disponiveis")
def times(busca: str = Query(None, description="Filtro por substring, ex: 'bra'")):
    nomes = core.listar_times(ESTADO["modelo"])
    if busca:
        b = busca.lower()
        nomes = [t for t in nomes if b in t.lower()]
    return {"total": len(nomes), "times": nomes}


@app.get("/prever", response_model=Previsao, summary="Probabilidade de vencedor")
def prever(
    casa: str = Query(..., description="Selecao mandante, ex: Mexico"),
    fora: str = Query(..., description="Selecao visitante, ex: South Africa"),
    campo_neutro: bool = Query(True, description="True em Copa (sede neutra)"),
):
    try:
        return core.prever_jogo(ESTADO["modelo"], casa, fora, campo_neutro=campo_neutro)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
