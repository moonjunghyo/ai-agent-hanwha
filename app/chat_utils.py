Message = dict[str, str]
Conversation = list[Message]

# step01/chat_utils.py



ALLOWED_ROLES = {"system", "user", "assistant"}


def make_message(role, content):
    return {"role": role, "content": content}


def add_message(conversation, role, content):
    conversation.append(make_message(role, content))


def format_history(conversation, show_system=False):
    lines = []
    for m in conversation:
        if m["role"] == "system" and not show_system:
            continue
        lines.append(f"[{m['role']}] {m['content']}")
    return "\n".join(lines)




if __name__ == "__main__":
    test = []
    add_message(test, "user", "테스트 메시지")
    print(format_history(test))

ALLOWED_ROLES = {"system", "user", "assistant"}

def is_valid_message(message: Message) -> bool: 
    content = message.get("content")
    return message.get("role") in ALLOWED_ROLES and isinstance(content, str) and bool(content.strip())

def trim_history(conversation: Conversation, max_messages: int = 2) -> Conversation: 
    system = [m for m in conversation if m["role"] == "system"]
    others = [m for m in conversation if m["role"] != "system"]
    return system + others[-max_messages:]

# 도전
def estimate_tokens(text: str) -> int: 
    return len(text) // 2 + 1

def total_tokens(conversation: Conversation) -> int: 
    return sum(estimate_tokens(m["content"]) for m in conversation)
