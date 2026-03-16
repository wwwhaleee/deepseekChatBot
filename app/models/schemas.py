"""定义请求/响应的数据结构"""

from pydantic import BaseModel, Field


class Message(BaseModel):
    """单条消息"""

    role: str = Field(..., description="角色: user | assistant | system")
    content: str = Field(..., description="消息内容")


class ChatRequest(BaseModel):
    """聊天请求"""

    message: str = Field(..., description="用户输入的问题")
    session_id: str | None = Field(None, description="会话 ID，用于记忆")
    stream: bool = Field(False, description="是否流式返回")


class ChatResponse(BaseModel):
    """聊天响应"""

    answer: str = Field(..., description="模型回复")
    session_id: str | None = Field(None, description="会话 ID")
    sources: list[dict] = Field(default_factory=list, description="检索来源")
