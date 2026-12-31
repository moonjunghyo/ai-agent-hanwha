# app/routers/chat.py
import logging

from fastapi import APIRouter, HTTPException, Path, status

from app.config import HISTORY_TOKEN_BUDGET, SYSTEM_PROMPT
from app.history import count_messages, trim_by_tokens
from app.conversation import Conversation, ConversationError
from app.llm import LLMError, generate_answer
from app.models import SESSION_ID_PATTERN, ChatRequest, ChatResponse, Message
from app.guards import check_answer, leaks_prompt, looks_like_injection
from app.schemas import ChatAnswer

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])

BLOCKED_ANSWER = ChatAnswer(
    answer="죄송하지만 그 요청은 도와드릴 수 없습니다. 사내 규정에 대해 질문해 주세요.",
    category="기타",
    found_in_rules=False,
    sources=[],
)

def open_conversation(session_id: str) -> Conversation: #이전 대화 불러오는 것/ conv는 Conversation 객체
    conv = Conversation.load(session_id)
    if len(conv) == 0:
        conv.add("system", SYSTEM_PROMPT)
    return conv


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest): # 사용자가 질문을 보내면 이 함수가 호출됨
    logger.info("[%s] 질문 수신 (%d자)", req.session_id, len(req.message))
    # ② chat() 함수 안 — 질문을 받은 직후 ("질문 수신" 로그 바로 다음 줄)
    if looks_like_injection(req.message): #injection 공격으로 보이는 질문인지 확인
        logger.warning("[%s] 프롬프트 인젝션 의심 입력", req.session_id)
    conv = open_conversation(req.session_id) #이전 대화 불러와서 conv에 저장(할당)

    try:
        conv.add("user", req.message)  #사용자 질문을 conv에 추가
    except ConversationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    to_send = trim_by_tokens(conv.messages, HISTORY_TOKEN_BUDGET) #대화 기록이 너무 길면 잘라서 LLM에 보낼 메시지(to_send)에 담음 / 토큰수 넘어가면 이전 메세지를 잘라내는 것.
    logger.info(
        "[%s] 보낼 메시지 %d/%d개, 약 %d토큰",
        req.session_id, len(to_send), len(conv.messages), count_messages(to_send),
    )
    try:
        result, _ = await generate_answer(to_send) # generate_answer()는 LLM 호출하는 함수, result는 ChatAnswer 객체/ resul,_ 이게 튜플이여서 result만 받고 뒤에는 날리고.
    except LLMError as e:
        logger.exception("[%s] LLM 호출 실패", req.session_id)
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))

    # ③ chat() 함수 안 — generate_answer() 다음, conv.add("assistant", ...) 전
    if leaks_prompt(result.answer, SYSTEM_PROMPT): # 차단
        logger.warning("[%s] 시스템 프롬프트 유출 차단", req.session_id)
        result = BLOCKED_ANSWER
    problems = check_answer(result)
    if problems:
        logger.warning("[%s] 답변 점검 경고: %s", req.session_id, problems)

    conv.add("assistant", result.answer) #result는 chatAnswer 객체, answer는 그 안의 속성 # assistant에 LLM이 생성한 답변을 추가
    conv.save() #conv 객체를 파일에 저장 (대화 기록을 유지하기 위해)
    logger.info("[%s] 응답 완료 (누적 질문 %d개, 분류 %s)", req.session_id, conv.user_turns, result.category)
    return ChatResponse(
        session_id=req.session_id,
        reply=result.answer,
        turns=conv.user_turns, #대화 몇번 했는지.
        category=result.category,
        found_in_rules=result.found_in_rules, #규정되어있는지
        sources=result.sources,
    )


@router.get("/{session_id}/history", response_model=list[Message])
def history(session_id: str = Path(pattern=SESSION_ID_PATTERN)):
    conv = Conversation.load(session_id)
    return [m for m in conv.messages if m["role"] != "system"]


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def reset(session_id: str = Path(pattern=SESSION_ID_PATTERN)):
    conv = Conversation(session_id)
    conv.save()
    logger.info("[%s] 대화 초기화", session_id)