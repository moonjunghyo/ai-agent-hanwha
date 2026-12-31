def greet(name):
    text = f"안녕하세요. {name}님. 사내 규정 도우미입니다."
    return text

greet("홍길동")

def greet(name):
    text = f"안녕하세요. {name}님."
    return lambda: text #람다함수로 text를 돌려줌

g1 = greet("홍길동")
print(g1())  #람다함수 실행
g2 = greet("김철수")
print(g2())  #람다함수 실행



def greet(name):
    text = f"안녕하세요. {name}님."
    return lambda: text #람다함수로 text를 돌려줌

greet("홍길동")

