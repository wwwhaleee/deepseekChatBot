"""会话记忆管理 (Redis 或内存字典)"""

from typing import Optional


class MemoryService:
    """简单的内存会话记忆"""

    def __init__(self):
        self._store: dict[str, list[dict]] = {}

    def get_history(self, session_id: str) -> list[dict]:
        """获取会话历史"""
        return self._store.get(session_id, [])

    def add_message(self, session_id: str, role: str, content: str) -> None:
        """添加消息到历史"""
        if session_id not in self._store:
            self._store[session_id] = []
        self._store[session_id].append({"role": role, "content": content})

    def clear(self, session_id: str) -> None:
        """清空会话"""
        self._store.pop(session_id, None)


# 可选：若配置了 Redis，可替换为 Redis 实现
# def get_memory_service() -> MemoryService:
#     settings = get_settings()
#     if settings.redis_url:
#         return RedisMemoryService(settings.redis_url)
#     return MemoryService()
