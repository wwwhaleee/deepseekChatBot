"""PDF 解析与清洗逻辑"""

from pathlib import Path
from pypdf import PdfReader


def load_pdf(path: str | Path) -> str:
    """加载 PDF 并提取文本"""
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            texts.append(_clean_text(text))
    return "\n\n".join(texts)


def _clean_text(text: str) -> str:
    """清洗文本：去多余空白、换行等"""
    lines = (line.strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)
