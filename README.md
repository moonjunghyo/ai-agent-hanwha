# 💬 사내 규정 도우미

사내 규정을 검색해 **근거 조항과 함께 답하고**, 연차 조회·신청까지 처리하는 LLM 업무 도우미입니다.
FastAPI 서버와 Streamlit 화면으로 나뉘어 있고, 답변 품질은 평가셋으로 측정하며 개선합니다.

> 회사(에이랩 주식회사), 취업규칙, 직원 기록은 모두 실습용 **가상 데이터**입니다.

![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)

## 이런 요청을 처리합니다

| 직원의 말 | 도우미가 하는 일 |
|---|---|
| "연차는 며칠 전에 신청해야 해?" | 취업규칙을 검색해 근거 조항과 함께 답합니다 |
| "내 연차 며칠 남았어?" | 본인의 올해 부여·사용·남은 일수를 조회합니다 |
| "다음 주 금요일에 연차 하루 신청해 줘" | 신청 내용을 보여 주고, 직원이 승인하면 처리합니다 |

## 주요 기능

- **근거를 보여 주는 규정 검색**: 취업규칙을 조항 단위로 나눠 검색하고, 답변에 쓴 조항과 검색된 원문을 함께 보여 줍니다.
- **하이브리드 검색**: 벡터 검색과 한국어 키워드 검색(Kiwi + BM25)을 RRF로 합칩니다. 질문 다시 쓰기와 리랭커는 설정으로 켜고 끕니다.
- **도구를 쓰는 에이전트**: 규정 검색, 연차 조회, 영업일 계산, 웹 검색 중 필요한 것을 골라 씁니다.
- **사람 승인 후 실행**: 연차 신청·취소는 직원이 승인·수정·거절한 뒤에만 처리합니다.
- **대화 기억**: 서버가 대화를 SQLite에 저장하고, 오래된 대화는 요약합니다.
- **평가 파이프라인**: 검색, 답변, 에이전트의 도구 선택을 각각 채점합니다.
- **MCP**: 규정 검색을 MCP 서버로 제공하고, 외부 MCP 시간 서버도 붙일 수 있습니다.

## 동작 구조

```mermaid
flowchart LR
    U[Streamlit 화면] --> API[FastAPI 서버]
    API -->|/agent| G[LangGraph 에이전트]
    API -->|/ask| R[RAG 체인]
    API -->|/chat| C[자유 대화]
    G --> T{도구}
    T --> R
    T --> HR[(인사 DB)]
    T --> W[웹 검색 · MCP]
    R --> V[(Chroma + BM25)]
    G --> L[LLM]
    R --> L
    C --> L
```

에이전트 그래프는 `요약 → 모델 판단 → 도구 실행 또는 승인 대기 → 답변` 순서로 돕니다.

## 설계에서 신경 쓴 점

- **직원 번호는 LLM이 정하지 않습니다.** 조회·신청 도구는 서버가 요청의 직원 번호에 묶어서 만들기 때문에, 모델이 인자로 다른 직원을 지정할 수 없습니다. 대화방 번호에도 직원 번호를 붙입니다.
- **쓰기 작업은 멈추고 묻습니다.** 연차 신청·취소는 LangGraph `interrupt`로 실행을 멈추고, 직원의 결정을 받은 뒤 이어서 실행합니다.
- **규칙은 코드로도 검사합니다.** 신청 도구가 3일 전 신청, 주말, 남은 연차를 직접 확인합니다. 조회는 읽기 전용 연결을 씁니다.
- **헛도는 에이전트를 끊습니다.** 같은 도구를 같은 인자로 되풀이하면 답변 단계로 넘기고, 전체 단계 수에도 상한이 있습니다.
- **평가가 실제 데이터를 바꾸지 않습니다.** 에이전트 평가는 인사 DB의 복사본으로 돌립니다.

## 기술 스택

| 영역 | 사용 기술 |
|---|---|
| 서버 · 화면 | FastAPI, Pydantic, Streamlit |
| LLM · 에이전트 | OpenAI, LangChain, LangGraph, MCP |
| 검색 | Chroma, OpenAI Embeddings, Kiwi, BM25, Cross-Encoder(선택) |
| 저장 | SQLite |
| 개발 도구 | uv, pytest, LangSmith(선택) |

## 시작하기

Python 3.13 이상과 [uv](https://docs.astral.sh/uv/), OpenAI API 키가 필요합니다.

```bash
git clone https://github.com/moonjunghyo/ai-agent-hanwha.git
cd ai-agent-hanwha
uv sync

cp .env.example .env                        # Windows: copy .env.example .env
# .env를 열어 OPENAI_API_KEY를 입력합니다

uv run python -m step05.make_hr_db          # 실습용 인사 DB 생성
uv run python -m step06.add_requests_table  # 연차 신청 테이블 추가
```

서버와 화면을 각각 다른 터미널에서 실행합니다.

```bash
uv run uvicorn app.main:app --reload   # API 문서: http://127.0.0.1:8000/docs
uv run streamlit run ui.py             # 화면:     http://127.0.0.1:8501
```

> 인사 DB의 연차 기록은 만든 해를 기준으로 합니다. 해가 바뀌면 두 DB 명령을 다시 실행하세요.

### 권장 검색 설정

기본 설정은 벡터 검색입니다. 아래 점수의 권장 구성을 쓰려면 `.env`를 다음과 같이 바꿉니다.

```dotenv
RULES_PATH=data/docs/alab_rules.txt
CHUNK_HEADER=chapter
VECTORDB_DIR=data/vectordb_v04
SEARCH_MODE=hybrid
QUERY_REWRITE=rewrite
RERANKER=none
```

벡터 DB는 첫 질문 때 만들어집니다. 문서나 저장 설정을 바꾸면 `VECTORDB_DIR`을 새 폴더로 지정하세요.
전체 설정 항목과 기본값은 [`app/config.py`](app/config.py)에 있습니다.

## API

| 메서드 | 주소 | 설명 |
|---|---|---|
| POST | `/agent` | 업무 도우미. 답변과 사용한 도구 기록, 승인이 필요하면 `pending` |
| POST | `/agent/resume` | 승인 대기 작업에 `approve` · `edit` · `reject` 전달 |
| POST | `/ask` | 규정 검색 답변. 검색된 조항과 실제 검색 문장 포함 |
| POST | `/chat` | 자유 대화 (규정 검색 없음) |
| GET | `/chat/{session_id}/history` | 대화 기록 조회 |
| DELETE | `/chat/{session_id}` | 대화 초기화 |
| GET | `/health` | 서버 상태 확인 |

## 에이전트 도구

| 도구 | 하는 일 | 조건 |
|---|---|---|
| `search_rules` | 사내 규정 검색 | 항상 |
| `my_leave` | 본인 연차 현황 조회 | 항상 |
| `submit_leave_request` | 연차 신청 | 승인 필요 |
| `cancel_leave_request` | 연차 신청 취소 | 승인 필요 |
| `add_business_days` | 영업일 계산 (법정 공휴일 제외 안 함) | 항상 |
| `today` / `get_current_time` | 오늘 날짜 확인 | `MCP_ENABLED=true`면 MCP 사용 |
| `web_search` | 규정 밖 공개 정보 검색 | `TAVILY_API_KEY`가 있을 때 |

규정 MCP 서버는 따로 실행합니다.

```bash
uv run python -m app.mcp_server          # stdio
uv run python -m app.mcp_server --http   # http://127.0.0.1:8001/mcp
```

## 평가 결과

### 검색 (35문항, k=4)

| 설정 | Hit@4 | MRR | Recall@4 | 문항당 시간 |
|---|---|---|---|---|
| vector | 89% | 0.80 | 87% | 0.22초 |
| hybrid | 97% | 0.88 | 95% | 0.20초 |
| **hybrid + rewrite (권장)** | **100%** | **0.93** | **98%** | 1.94초 |
| hybrid + cross-encoder | 100% | 0.97 | 97% | 3.20초 |

### 답변 (45문항, 3회 평균)

| 구성 | 전체 통과율 | 출처 정확도 | 평균 응답 |
|---|---|---|---|
| vector 검색 | 93% | 89% | 3.1초 |
| **hybrid + rewrite** | **96%** | **99%** | 4.3초 |

### 에이전트 (3회 평균)

| 버전 | 문항 수 | 도구 선택 | 규칙 통과 | 둘 다 통과 | 문항당 |
|---|---|---|---|---|---|
| `create_agent` | 12 | 97% | 94% | 92% | 6.6초 |
| LangGraph + 기억 + 승인 | 17 | 94% | 100% | 94% | 4.7초 |

승인이 필요한 문항은 모든 회차에서 100% 통과했습니다. 두 버전은 문항 수가 달라 직접 비교하기 어렵습니다.

## 테스트와 평가

```bash
# 테스트 (LLM 호출 없음)
uv run pytest tests/test_agent.py tests/test_graph.py tests/test_hybrid.py tests/test_rag.py tests/test_graders.py

# 평가 (API 비용 발생)
uv run python -m evals.retrieval --search hybrid --rewrite rewrite --label 이름
uv run python -m evals.run_eval --rag --runs 3 --label 이름
uv run python -m evals.agent_eval --runs 3 --label 이름
```

`tests/test_eval.py`는 실제 LLM을 호출하므로 `uv run pytest`를 그대로 실행하면 비용이 듭니다.

## 폴더 구조

```
app/
├── main.py          FastAPI 앱
├── config.py        .env 설정
├── routers/         agent · ask · chat · memos(실습용)
├── agent/           도구 정의와 에이전트 실행
├── graph/           LangGraph 에이전트 · 검색 재시도 그래프
├── rag/             문서 로더 · 조항 분할 · 검색 · 리랭커
└── mcp_server.py    규정 검색 MCP 서버
prompts/             시스템 · 채점 · 질문 다시 쓰기 프롬프트
data/docs/           가상 취업규칙 (pdf · txt · hwp)
evals/               평가셋과 채점 코드
tests/               pytest 테스트
ui.py                Streamlit 화면
step01/ ~ step06/    단계별 학습 코드
복습용/              학습 정리 노트
```

## 개발 과정

| 버전 | 내용 |
|---|---|
| v0.1 | FastAPI + Streamlit 챗봇 |
| v0.2 | 프롬프트 개선, 평가셋과 채점기 |
| v0.3 | 조항 단위 RAG, LangChain 전환 |
| v0.4 | 하이브리드 검색, 질문 다시 쓰기, 리랭커 |
| v0.5 | 도구를 쓰는 에이전트, MCP |
| v0.6 | LangGraph, 대화 기억, 사람 승인, 규정 MCP 서버 |

## 알려진 한계

- **인증이 없습니다.** `employee_id`를 요청으로 받으므로 다른 직원 번호를 넣을 수 있습니다. 외부에 공개하는 서비스에는 그대로 쓸 수 없습니다.
- 프롬프트 인젝션 의심 입력은 기록만 하고 차단하지 않습니다.
- MCP 서버의 HTTP 모드에도 인증이 없습니다 (로컬 전용).
- 영업일 계산은 법정 공휴일을 반영하지 않습니다.
- 부서장 승인 흐름은 없습니다. 신청은 `신청` 상태로 남습니다.
- 화면의 승인 카드는 연차 신청에 맞춰져 있어, 취소 승인 때 시작일과 일수가 `None`으로 보입니다.
- 대화 저장 파일(`data/checkpoints.db`)을 정리하는 규칙이 없습니다.
