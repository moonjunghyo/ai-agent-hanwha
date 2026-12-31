# app/routers/ask.py
import logging
from typing import Literal

import openai
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from app.guards import check_answer, check_sources_exist, looks_like_injection

from app.config import TOP_K
from app.llm import LLMError
from app.rag.chain import build_rag_chain, format_docs

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ask", tags=["ask"])

rag_chain = None  # k마다 체인을 하나씩 만들어 둔다 #rag/chain.py의 build_rag_chain()으로 만들어진 RAG 체인 객체를 담는 전역 변수. ask() 함수 안에서 rag_chain을 사용하려면 global로 선언해야 함.
# rag_chains = None  # v0.3 이전: 하나만 만들어 쓰고, k를 바꾸면 새로 만든다

class Turn(BaseModel): #baseModel은 pydantic에서 제공하는 모델. Turn은 이전 대화 내용을 담는 모델. role은 user인지 assistant인지, content는 질문 내용
    role: Literal["user", "assistant"]
    content: str = Field(max_length=2000)

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000, examples=["연차는 며칠 전에 신청해야 해?"])
    k: int = Field(default=TOP_K, ge=1, le=10)  # 검색할 조항 수
    history: list[Turn] = Field(default_factory=list, max_length=6)  # STEP 04: 앞 대화 (최근 6개까지)

class Context(BaseModel):
    article: str
    title: str
    text: str
    rerank_score: float | None = None  # STEP 04: 리랭커를 켰을 때만 채워진다


class AskResponse(BaseModel):
    answer: str
    category: str
    found_in_rules: bool
    sources: list[str]
    search_query: str  # STEP 04: 검색에 실제로 쓴 질문 (앞 대화를 보고 다시 쓴 질문)
    contexts: list[Context]  # 검색으로 찾은 조항 (화면에서 근거로 보여 준다)


@router.post("", response_model=AskResponse)
async def ask(req: AskRequest):
    global rag_chain #맨 위쪽 rag_chain = None으로 선언되어있음. rag_chain은 build_rag_chain()으로 만들어진 RAG 체인 객체를 담는 전역 변수. ask() 함수 안에서 rag_chain을 사용하려면 global로 선언해야 함.
    if looks_like_injection(req.question):
        logger.warning("프롬프트 인젝션 의심 입력")

    try:
        if rag_chain is None:
            rag_chain = build_rag_chain()
        state = await rag_chain.ainvoke({"question": req.question, "history": [t.model_dump() for t in req.history]})
    except LLMError as e:
        logger.exception("RAG 답변 실패")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except openai.APIError as e:  # 검색 단계(벡터 DB 만들기·질문 임베딩)에서 난 오류 — 키·네트워크 문제가 대부분이다
        logger.exception("조항 검색 실패")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="조항 검색에 실패했다. API 키와 네트워크를 확인해야 한다") from e

    result, _ = state["answer"]
    docs = state["docs"]
    found = [d.metadata["article"] for d in docs]
    logger.info("검색된 조항 %s → 답변 근거 %s", found, result.sources)
    problems = check_answer(result) + check_sources_exist(result, format_docs(docs)) #check_answer()는 답변에 문제가 있는지 확인, check_sources_exist()는 답변에 나온 근거가 실제로 존재하는지 확인
    if problems:
        logger.warning("답변 점검 경고: %s", problems)

    return AskResponse(
        answer=result.answer,
        category=result.category,
        found_in_rules=result.found_in_rules,
        sources=result.sources,
        search_query=state["standalone"],
        contexts=[Context(article=d.metadata["article"], title=d.metadata["title"], text=d.page_content,
                          rerank_score=d.metadata.get("rerank_score")) for d in docs],
    )