# app/llm.py
import logging

import openai
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from app.config import MAX_OUTPUT_TOKENS, MODEL_NAME, REASONING_EFFORT
from app.schemas import ChatAnswer #chatanswer는 스키마로 규정되어있음. 규정되어있는대로 반환. 

logger = logging.getLogger(__name__)

# STEP 02의 AsyncOpenAI 대신 LangChain의 ChatOpenAI를 쓴다. Responses API를 그대로 쓰도록 켠다.
chat_model = ChatOpenAI(
    model=MODEL_NAME, #호출할때 어떤 모델을 쓸지 지정
    use_responses_api=True,
    reasoning={"effort": REASONING_EFFORT},
    max_tokens=MAX_OUTPUT_TOKENS,
    timeout=30,
    max_retries=2,
)

# ChatAnswer 모양으로 답을 받는 모델. include_raw=True면 원래 응답(토큰 사용량)도 함께 받는다.
answer_model = chat_model.with_structured_output(ChatAnswer, include_raw=True) #include_raw가 없으면 ChatAnswer만 받는다. 토큰 사용량을 확인하려면 include_raw=True가 필요하다.
#raw : 날것. 원본 


class LLMError(Exception):
    """LLM 호출에 실패했을 때"""


async def generate_answer(messages: list[dict[str, str]]) -> tuple[ChatAnswer, dict[str, int]]: #이전 대화 내용이 매개변수로 넘어오면 ChatAnswer(result)와 토큰 사용량을 반환한다. 
    """대화를 보내고 ChatAnswer와 토큰 사용량을 돌려준다. (STEP 02와 쓰는 법이 같다)"""
    try:
        result = await answer_model.ainvoke(messages)
    except openai.AuthenticationError as e:
        logger.error("API 키 인증 실패")
        raise LLMError("API 키를 확인해야 한다") from e
    except (openai.RateLimitError, openai.APITimeoutError, openai.APIConnectionError) as e:
        logger.warning("LLM 일시 오류: %s", type(e).__name__)
        raise LLMError("잠시 후 다시 시도해야 한다") from e
    except openai.APIError as e:
        logger.error("LLM 호출 실패: %s", type(e).__name__)
        raise LLMError("LLM 호출에 실패했다") from e
    except ValidationError as e:
        logger.error("응답이 스키마와 맞지 않는다: %s", e.error_count())
        raise LLMError("답변 형식이 올바르지 않다") from e

    answer = result["parsed"] #results는 비동기실행에 나온 답변을 answer에 저장. 저장한는 형식은 'parsed'로 저장. parsed는 ChatAnswer 객체
    if answer is None:  # 형식에 맞는 답을 받지 못했다 (parsing_error에 이유가 있다)
        logger.warning("구조화 응답을 받지 못했다: %s", result["parsing_error"])
        raise LLMError("답변을 끝까지 받지 못했다")
    if not answer.answer.strip(): #내용이 없으면 부정에 부정을 해서 true가 됨. answer.answer.strip()이 비어있으면 False, not False = True
        logger.warning("빈 답변을 받았다")
        raise LLMError("답변을 받지 못했다. 다시 시도해야 한다")

    meta = result["raw"].usage_metadata or {} #메타에서 사용량을 분리하는 것. #메타 데이터에서 사용량만 뽑아서 meta에 저장. usage_metadata는 토큰 사용량을 담고 있음.
    usage = {"input": meta.get("input_tokens", 0), "output": meta.get("output_tokens", 0)} 
    reasoning = meta.get("output_token_details", {}).get("reasoning", 0)
    logger.info("LLM 응답 완료 (입력 %d / 출력 %d / 그중 추론 %d 토큰)", usage["input"], usage["output"], reasoning)
    return answer, usage #chatanswer 객체와 토큰 사용량을 반환.