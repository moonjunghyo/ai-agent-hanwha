from app.conversation import Conversation, ConversationError
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

conv = Conversation.load("me")
print(f"이전 대화 {len(conv)}개를 불러왔다.")

print("앵무새 챗봇입니다. '종료'를 입력하면 끝납니다.")
# conversation = []  #9장 확장에는 쓸모없어서 숨기기
SESSION_ID = "me"
conversation = conv.messages 

    # 도전 — step01/parrot.py 수정
banned = ["비밀번호", "주민번호", "계좌"]


while True:
    user_input = input("👤 ").strip()
    if user_input == "종료":
        break
    if user_input == "기록":
        for m in conversation:
            print(f"   [{m['role']}] {m['content']}")
        continue
    if any(word in user_input for word in banned):
        print("🤖 민감한 정보는 입력하지 마세요.")
        logger.warning("금칙어가 포함된 입력을 차단했다")   # 원문은 남기지 않는다
        continue
    if not user_input:
        continue

    logger.info("사용자 입력: %s", user_input)          # 금칙어 검사를 통과한 뒤에
    try:
        conv.add("user", user_input)
    except ConversationError as e:
       print(f"🤖 {e}")
       continue    
    reply = f"'{user_input}'라고 하셨네요."
    # 앵무새(assistant) 역할로 reply를 conversation리스트에 추가
    #conversation.append({"role": "assistant", "content": reply})
    conv.add("assistant", reply)
    #save_conversation(SESSION_ID, conversation)
    conv.save()
    print(f"🤖 {reply}")

print(f"총 메시지 수: {len(conversation)}")

