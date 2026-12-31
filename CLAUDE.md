# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

사내 규정 질문에 답하는 LLM 챗봇(에이랩 주식회사). FastAPI 서버(`app/`)와 Streamlit 화면(`ui.py`)이 분리되어 있고, `evals/`에 답변 품질 평가 파이프라인이 있다. 설치·API 표·점수표는 `README.md`를 본다.

## 명령어

```
uv sync                                    # 설치 (.env.example을 .env로 복사해 OPENAI_API_KEY 입력)
uv run uvicorn app.main:app --reload       # 서버 (http://127.0.0.1:8000/docs)
uv run streamlit run ui.py                 # 화면. 서버가 먼저 떠 있어야 한다 (API_URL은 ui.py에 하드코딩)
uv run pytest                              # 테스트 (pythonpath=".", testpaths=["tests"])
uv run pytest tests/test_graders.py::test_injection_detector   # 테스트 하나
uv run python -m evals.run_eval --runs 3 --label 이름 [--with-rules]   # 평가, 결과는 evals/results/*.json
uv run python -m evals.compare 결과A.json 결과B.json                     # 두 결과에서 통과한 문항 비교
```

- `tests/test_eval.py`는 실제 LLM을 호출하므로 비용이 든다. 통과 기준은 `MIN_PASS_RATE`(기본 0.8). 비용 없이 돌리려면 `tests/test_graders.py`만 실행한다.
- `step01~03/`의 실습 스크립트는 프로젝트 루트에서 실행해야 `app.*` import와 `data/...` 상대경로가 맞는다 (예: `uv run python -m step03.split_long`).

## 아키텍처

**요청 흐름** — `ui.py` → `app/main.py` → `app/routers/chat.py::chat()`:
1. `models.ChatRequest`가 session_id(영문·숫자·`_-`, 파일 이름으로 쓰임)와 금칙어를 검증한다.
2. `guards.looks_like_injection`은 의심되면 경고 로그만 남기고 차단하지 않는다.
3. `Conversation.load`로 `data/conversations/{session_id}.json`을 읽고, 비어 있으면 `SYSTEM_PROMPT`를 넣는다.
4. `history.trim_by_tokens`가 system은 유지하고 최근 메시지부터 `HISTORY_TOKEN_BUDGET` 안에서 남긴다.
5. `llm.generate_answer`가 LangChain `ChatOpenAI`(Responses API) + `with_structured_output(ChatAnswer)`로 호출한다. 모든 실패는 `LLMError`로 바뀌어 라우터에서 503이 된다.
6. `guards.leaks_prompt`가 걸리면 `BLOCKED_ANSWER`로 교체한다. `guards.check_answer`는 경고 로그만 남긴다. 그다음 저장하고 `ChatResponse`를 돌려준다.

**프롬프트** — `prompts/*.md`를 `app/prompts.py::load_prompt`가 읽어 `{{키}}`를 치환하고, 채우지 않은 자리가 남으면 `ValueError`. `config.SYSTEM_PROMPT`는 import 시점에 만들어진다. `grounded.md`는 근거 문서를 넣을 때, `judge.md`는 채점자용.

**설정** — `app/config.py`가 `.env`에서 `MODEL_NAME`(기본 `gpt-6-luna`), `REASONING_EFFORT`, `MAX_OUTPUT_TOKENS`, `HISTORY_TOKEN_BUDGET`, `JUDGE_EFFORT`를 읽는다.

**평가 파이프라인** — `evals/dataset.jsonl`의 문항마다 `run_eval.evaluate_item`이 스키마 → `graders.grade_rule` → `graders.grade_judge`(LLM 채점자) 순서로 채점한다. 앞 단계에서 떨어지면 다음 단계는 호출하지 않는다. 문항 유형은 format/classify/refuse/grounded/injection이고 동시 요청은 5개로 제한된다. 문항에 `context`가 있으면(또는 `--with-rules`면) `grounded.md`로 규정을 시스템 프롬프트에 넣는다.

**RAG 조각** — `app/rag/loader.load_document`가 확장자(txt·md·pdf·hwp·docx)로 로더를 고르고, `splitter.split_by_article`이 `제N조 (제목)` 정규식 기준으로 조항 하나 = 청크 하나로 자르며 메타데이터(article, title, chapter)를 붙인다. 아직 `/chat` 흐름에는 연결되어 있지 않아 서버는 규정 본문을 모른다(README "알려진 한계"). 규정 원문은 `data/regulations.txt`, `data/docs/`에 있다.

## 주의할 점

- `app/chat_utils.py`와 `app/history.trim_by_turns` 같은 step01·02 연습용 코드가 `app/`에 남아 있다. 실제 서버가 쓰는 건 `conversation.py`, `history.py`, `guards.py`다. 루트의 `main.py`는 빈 스텁이다.
- `.docx` 로더(`load_docx`)는 `python-docx`가 필요한데 `pyproject.toml`의 dependencies에 아직 없다. 쓰려면 `uv add python-docx`.
- 로그(`data/ai_agent.log`)와 대화 파일이 `data/`에 쌓인다.
