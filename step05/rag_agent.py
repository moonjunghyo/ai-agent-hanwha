# step05/rag_agent.py — 4장: 내 RAG를 도구로 쓰는 에이전트 (LLM 호출 비용이 든다)
import asyncio
import time

from langchain.agents import create_agent

from app.agent.service import extract_steps
from app.agent.tools import add_business_days, search_rules, today
from app.llm import chat_model
from app.prompts import load_prompt
from app.schemas import ChatAnswer
from app.agent.simple_agent import SimpleAgent

agent = create_agent(
    chat_model,
    [search_rules, today, add_business_days],
    system_prompt=load_prompt("agent", company="에이랩 주식회사"),
    response_format=ChatAnswer,  # 마지막 답을 ChatAnswer 모양으로 받는다
)
simple = SimpleAgent(chat_model, [search_rules, today, add_business_days], load_prompt("agent", company="에이랩 주식회사"))

QUESTIONS = [
    "안녕하세요",
    "할머니가 돌아가시면 휴가 며칠 받아?",  # d10
    "다음 달에 부산 출장이 있는데 노트북을 가져가야 하고 출장비도 궁금하고 다녀와서 보고서는 언제 내는지도 알려줘",  # f03
]


async def main() -> None:
    for question in QUESTIONS:
        start = time.perf_counter()
        a = await simple.run(question)
        t1 = time.perf_counter() - start
        start = time.perf_counter()
        state = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
        t2 = time.perf_counter() - start
        print(f"{question[:20]:<22} SimpleAgent {len(a.steps)}회 {t1:.1f}초 | create_agent {len(extract_steps(state['messages']))}회 {t2:.1f}초")


asyncio.run(main())