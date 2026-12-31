text = "제 비밀번호는 abc123 입니다"
print(text.replace("abc123", "******"))

header = "제3조 (출장)"
parts = header.split(" ")
number = parts[0]
num = parts[1]
print(number, num)
print(number, "/", num.strip("()"))

role = "user"
content = "연차는 며칠이야?"

