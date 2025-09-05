def chat_id(user1: str, user2: str) -> str:
    """Generate unique chat id for two users"""
    return "_".join(sorted([user1, user2]))
