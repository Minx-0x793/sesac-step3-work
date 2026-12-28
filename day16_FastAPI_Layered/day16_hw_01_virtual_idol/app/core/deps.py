import logging
from typing import Annotated

from fastapi import Depends
from langchain_upstage import ChatUpstage
from langgraph.graph.state import CompiledStateGraph

from app.agents.idol_agent import build_agent
from app.core.config import settings


def get_model():
    if not settings.upstage_api_key:
        return None
    try:
        return ChatUpstage(model="solar-mini-4-5", api_key=settings.upstage_api_key,
                           base_url="https://api.upstage.ai/v1", timeout=45, max_retries=1)
    except ImportError as exc:
        if "socksio" not in str(exc):
            raise
        logging.getLogger(__name__).error("SOCKS 프록시 연결에 필요한 socksio가 없습니다.")
        return None


def get_agent(model: Annotated[ChatUpstage | None, Depends(get_model, scope="lifespan")]):
    return build_agent(model) if model is not None else None


AgentDep = Annotated[CompiledStateGraph | None, Depends(get_agent, scope="lifespan")]
