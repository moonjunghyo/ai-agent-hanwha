# with open("data/regulations.txt", "r", encoding="utf-8") as f:
#     text = f.read()

# print(type(text))
# print(len(text))
# print(text.splitlines()[0])

# with open("data/regulations.txt", "r", encoding="utf-8") as f:
#     lines = f.readlines()

# print(len(lines))
# print(repr(lines[2]))

# with open("data/regulations.txt", "r", encoding="utf-8") as f:
#     for line in f:
#         line = line.strip()
#         if "연차" in line:
#             print(line)

# with open("data/regulations.txt", "r", encoding="utf-8") as f:
#     titles = [line.strip() for line in f if line.startswith("제") and "조 (" in line]

# print(titles)

# with open("data/chat.log", "w", encoding="utf-8") as f:
#     f.write("[09:30] user: 연차는 며칠이야?\n")

# with open("data/chat.log", "a", encoding="utf-8") as f:
#     f.write("[09:30] assistant: 연 15일이다.\n")

# with open("data/chat.log", "r", encoding="utf-8") as f:
#     print(f.read())

#     import json

# conversation = [
#     {"role": "user", "content": "연차는 며칠이야?"},
#     {"role": "assistant", "content": "입사 1년 이상이면 연 15일이다."},
# ]

# s = json.dumps(conversation)
# print(type(s))
# print(s)

# data = json.loads('{"role": "user", "content": "출장비 한도는?", "count": 3, "ok": true, "memo": null}')
# print(type(data))
# print(data)

# with open("data/conversation.json", "w", encoding="utf-8") as f:
#     json.dump(conversation, f, ensure_ascii=False, indent=2)

# with open("data/conversation.json", "r", encoding="utf-8") as f:
#     loaded = json.load(f)

# print(type(loaded), len(loaded))
# print(loaded[-1]["content"])
# print(loaded == conversation)

# print(id(loaded), id(conversation)) #주소값이 다른데 true가 나오는 이유는 loaded와 conversation이 같은 값을 가지고 있기 때문이다.

from pathlib import Path

p = Path("data") / "conversations" / "user01.json"
print(p)
print(p.name, p.stem, p.suffix)
print(p.parent) #parent는 상위 폴더를 의미한다.
print(p.exists()) #exists()는 해당 경로가 존재하는지 true/false로 반환한다.
print(Path("data/regulations.txt").exists())

# 기본
def search_regulations(keyword, path="data/regulations.txt"):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if keyword in line]

for line in search_regulations("보안"):
    print(line)

    # 확장
sections = {}
current = None
with open("data/regulations.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line.startswith("제") and "조 (" in line:
            current = line
            sections[current] = []
        elif line and current:
            sections[current].append(line)

for title, body in sections.items():
    print(title, len(body))