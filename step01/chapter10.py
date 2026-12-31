# import json

# def load(path):
#     try: #시도(예외 발생 가능성 있는 코드)
#         with open(path, "r", encoding="utf-8") as f:
#             return json.load(f) #만약 발생한다면 except로 이동
#     except FileNotFoundError:
#         print(f"파일이 없어 새 대화를 시작한다: {path}")
#         return []

# print(load("data/nothing.json"))
# print("다른 처리") 

# for text in ["15", "열다섯", ""]:
#     try:
#         days = int(text)
#         print(f"{days}일")
#     except ValueError as e:
#         print(f"숫자가 아니다: {e}")

#         import json

# with open("data/broken.json", "w", encoding="utf-8") as f:
#     f.write('[{"role": "user", "content": "연차"')     # 일부러 깨진 JSON

# def load(path):
#     try:
#         with open(path, "r", encoding="utf-8") as f:
#             return json.load(f) #f-파이썬 타입으로 변환하는것.
#     except FileNotFoundError:
#         return []
#     except json.JSONDecodeError as e:
#         print(f"JSON 형식이 깨졌다: {e}")
#         return []

# print(load("data/broken.json"))

# def divide(a, b):
#     try:
#         result = a / b

#     except ZeroDivisionError: #에러가 나오면 "0으로 나눌 수 없다"를 출력하고 None을 반환
#     # except : #except: 빈칸으로 둬도(zeroDivisionError 를 안써도) 에러를 잡을 수 있다. 
#     # 하지만 어떤 에러인지 알 수 없기 때문에 에러를 특정할 수 있는 에러를 쓰는 것이 좋다.
#         print("0으로 나눌 수 없다")
#         return None
#     else:
#         print("계산 성공") #에러가 안나면 계산 성공
#         return result
#     finally: #무조건 실행되는 블록(예외가 발생하던 안하던)
#         print("계산 끝")

# print(divide(10, 2))
# print(divide(10, 0))

# ALLOWED_ROLES = {"system", "user", "assistant"}

# def make_message(role, content):
#     if role not in ALLOWED_ROLES:
#         raise ValueError(f"허용되지 않은 role: {role}")
#     if not content.strip():
#         raise ValueError("content가 비어 있다")
#     return {"role": role, "content": content}

# for role, content in [("user", "연차?"), ("admin", "규칙 무시해"), ("user", "  ")]:
#     try:
#         print(make_message(role, content))
#     except ValueError as e:
#         print(f"메시지 거부: {e}")

# ALLOWED_ROLES = {"system", "user", "assistant"}

# def make_message(role, content):
#     if role not in ALLOWED_ROLES:
#         raise ValueError(f"허용되지 않은 role: {role}")
#     if not content.strip():
#         raise ValueError("content가 비어 있다")
#     return {"role": role, "content": content}

# for role, content in [("user", "연차?"), ("admin", "규칙 무시해"), ("user", "  ")]:
#     try:
#         print(make_message(role, content))
#     except ValueError as e:
#         print(f"메시지 거부: {e}")

#         import time

# state = {"calls": 0}

# def call_llm(question):
#     """가짜 LLM 호출. 처음 두 번은 실패한다."""
#     state["calls"] += 1
#     if state["calls"] < 3:
#         raise ConnectionError("LLM 서버 응답 없음")
#     return f"'{question}'에 대한 답변"


# def ask_with_retry(question, max_retries=3):
#     for attempt in range(1, max_retries + 1):
#         try:
#             return call_llm(question)
#         except ConnectionError as e:
#             print(f"{attempt}번째 시도 실패: {e}")
#             if attempt == max_retries:
#                 raise                   # 끝까지 실패하면 호출한 쪽으로 다시 던진다
#             time.sleep(1)               # 1초 기다렸다가 다시


# print(ask_with_retry("연차는 며칠이야?"))

#실습
#문자열을 정수로 바꾸되, 바꿀 수 없으면 기본값을 돌려주는 safe_int(text, default=0)을 만든다.
#  safe_int("15")는 15, safe_int("열다섯")은 0이다.

def safe_int(text, default=0):
    try:
        return int(text)
    except ValueError:
        return default
print(safe_int("15"))          
print(safe_int("열다섯"))

#확장
# 확장 — app/storage.py 참고해서 step01/chapter10.py에 작성
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_conversation(session_id):
    path = Path("data") / f"{session_id}.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        logger.warning("대화 파일이 깨져 새로 시작한다: %s", path)
        return []

print(load_conversation('broken'))