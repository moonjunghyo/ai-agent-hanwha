# import datetime
# import random
# import math

# now = datetime.datetime.now()
# print(type(now))
# print(now.strftime("%Y-%m-%d %H:%M"))

# greetings = ["안녕하세요!", "반갑습니다!", "무엇을 도와드릴까요?"]
# print(random.choice(greetings))

# print(math.ceil(7 / 2))

# # step01/chapter08.py
# import app.chat_utils as chat_utils

# conversation = []
# chat_utils.add_message(conversation, "system", "너는 사내 규정 도우미다.")
# chat_utils.add_message(conversation, "user", "연차는 며칠이야?")
# print(chat_utils.format_history(conversation, show_system=True))
# print(chat_utils.ALLOWED_ROLES)

# # step01/chapter08.py
# from app.chat_utils import add_message, format_history

# conversation = []
# add_message(conversation, "user", "연차는 며칠이야?")
# add_message(conversation, "assistant", "입사 1년 이상이면 연 15일이다.")
# print(format_history(conversation))

# import os
# from dotenv import load_dotenv

# load_dotenv()          # .env 파일을 읽어 환경 변수로 등록

# api_key = os.getenv("OPENAI_API_KEY")
# model = os.getenv("MODEL_NAME", "gpt-6-luna")
# timeout = os.getenv("TIMEOUT_SECONDS", "30")

# print("API 키 설정 여부:", bool(api_key))
# print(f"모델: {model}")
# print(f"타임아웃: {timeout} ({type(timeout).__name__})")
# print(os.getenv("NOT_EXIST"))

#실습
from app.chat_utils import (
    add_message,
    format_history,
    is_valid_message,
    trim_history,
)


def main():
    history = []
    add_message(history, "system", "너는 사내 규정 도우미다.")
    add_message(history, "assistant", "입사 1년 이상이면 연 15일이다.")
    add_message(history, "user", "출장비 한도는?")

    valid = [msg for msg in history if is_valid_message(msg)]
    trimmed = trim_history(valid, max_messages=2)

    print(format_history(trimmed, show_system=True))


if __name__ == "__main__":
    main()
