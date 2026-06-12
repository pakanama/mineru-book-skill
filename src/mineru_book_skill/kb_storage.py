import os
import json
from typing import Optional


def save_structured_doc(structured: dict, markdown_text: str, output_path: str) -> str:
    """保存结构化文档为JSON文件"""
    doc = {
        "doc_id": _slugify(structured.get("title", "untitled")),
        "title": structured.get("title", ""),
        "author": structured.get("author", ""),
        "created_at": "",
        "toc": structured.get("toc", []),
        "full_markdown": markdown_text,
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    file_size = os.path.getsize(output_path)
    print(f"  Structured doc saved: {output_path} ({file_size / 1024 / 1024:.1f} MB)")
    return output_path


def load_structured_doc(json_path: str) -> dict:
    """加载结构化文档"""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def list_books(data_dir: str) -> list[dict]:
    """列出data目录下所有已构建的书籍"""
    books = []
    if not os.path.isdir(data_dir):
        return books

    for name in os.listdir(data_dir):
        json_path = os.path.join(data_dir, name, "structured.json")
        if os.path.isfile(json_path):
            with open(json_path, "r", encoding="utf-8") as f:
                doc = json.load(f)
            books.append({
                "doc_id": doc.get("doc_id", name),
                "title": doc.get("title", name),
                "author": doc.get("author", ""),
                "chapters": len(doc.get("toc", [])),
                "path": json_path,
            })

    return books


def get_chapter_content(doc: dict, chapter_id: str) -> Optional[str]:
    """获取指定章节的完整markdown内容"""
    for entry in doc["toc"]:
        if entry["chapter_id"] == chapter_id:
            start = entry["start_offset"]
            end = entry["end_offset"]
            return doc["full_markdown"][start:end]
    return None


def find_section_by_title(doc: dict, keyword: str) -> list[dict]:
    """在TOC中模糊搜索标题"""
    results = []
    for entry in doc["toc"]:
        if keyword.lower() in entry["title"].lower():
            results.append(entry)
    return results


def _slugify(text: str) -> str:
    """将中文标题转为英文slug"""
    import re
    # 简单处理：只保留字母数字和连字符
    slug = re.sub(r"[^\w\-]", "-", text.lower())
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "doc"
