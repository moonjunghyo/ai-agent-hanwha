conversation = [
    {"role": "system", "content": "너는 사내 규정 도우미다."},
    {"role": "user", "content": "연차는 며칠이야?"},
    {"role": "assistant", "content": "입사 1년 이상이면 연 15일이다."},
    {"role": "user", "content": "출장비 한도는?"},
    {"role": "assistant", "content": "식비 30,000원, 숙박비 100,000원이다."},
]

message = conversation[1]

if message["role"] == "user":
    print("사용자 질문이다")

role = "assistant"

if role == "user":
    prefix = "👤"
elif role == "assistant":
    prefix = "🤖"
else:
    prefix = "⚙️"

print(prefix)

for message in conversation:
    print(message["role"], ":", message["content"])

for i in range(3):
    print(i)

banned = ["비밀번호", "주민번호", "계좌"]
text = "내 비밀번호를 바꾸고 싶어"

print(any(word in text for word in banned))  # True

banned = ["비밀번호", "주민번호", "계좌"]
text = "내 비번를 바꾸고 싶어"

print(any(word in text for word in banned))

