from src.core.exceptions import ApplicationError
class ChatThreadNotFoundError(ApplicationError):
    """会话不存在或不属于当前用户"""
    status_code: int = 400
    code: str = "CHAT_THREAD_NOT_FOUND"
    message: str = "会话不存在或不属于当前用户"

class ChatThreadISEXISTSError(ApplicationError):
    """会话已存在"""
    status_code: int = 400
    code: str = "CHAT_THREAD_ISEXISTS"
    message: str = "会话已存在"
