"""文本分块策略"""

from langchain.text_splitter import RecursiveCharacterTextSplitter


def get_splitter(
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    separators: list[str] | None = None,
) -> RecursiveCharacterTextSplitter:
    """获取文本分块器"""
    if separators is None:
        separators = ["\n\n", "\n", "。", "，", " ", ""]
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=separators,
        length_function=len,
    )
