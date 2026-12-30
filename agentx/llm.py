from functools import lru_cache
from typing import Optional
from langchain_openai import ChatOpenAI
from agentx.config import settings

@lru_cache(maxsize=1)
def get_llm() -> Optional[ChatOpenAI]:
    # Return None when no key is configured; the workflow then uses demo mode.
    if not settings.openai_api_key:
        return None
    kwargs = {
        "model": settings.openai_model,
        "api_key": settings.openai_api_key,
        "temperature": 0.2,
        "timeout": 60,
        "max_retries": 2,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return ChatOpenAI(**kwargs)

def ask_llm(prompt: str) -> Optional[str]:
    llm = get_llm()
    if llm is None:
        return None
    response = llm.invoke(prompt)
    return str(response.content)
