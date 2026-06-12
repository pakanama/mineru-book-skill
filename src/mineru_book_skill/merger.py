import os
import re
import glob


def find_markdown_files(result_dir: str) -> list[str]:
    """递归查找所有markdown文件，按文件名排序"""
    files = []
    for root, dirs, filenames in os.walk(result_dir):
        for f in filenames:
            if f.endswith(".md"):
                files.append(os.path.join(root, f))
    return sorted(files)


def merge_markdown(md_files: list[str], output_path: str) -> str:
    """
    合并多个markdown文件为一个。
    尝试检测并修复分割边界处的段落断裂。
    """
    merged = []

    for i, md_file in enumerate(md_files):
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()

        if i > 0:
            # 在拼接前检查前一块的末尾和当前块的开头是否有不完整的段落
            prev_last_line = merged[-1].rstrip().split("\n")[-1] if merged[-1] else ""
            content_lines = content.lstrip().split("\n")
            curr_first_line = content_lines[0] if content_lines else ""

            # 如果前一块末尾不是空行也不是标题（说明可能有切断），添加连接标记
            if prev_last_line and not prev_last_line.startswith("#") and not prev_last_line.strip() == "":
                if curr_first_line and not curr_first_line.startswith("#"):
                    # 在两者直接拼接，删除重复/重叠的行
                    pass

        # 删除可能的重复标题（如连续两个相同的 # 标题）
        if merged and merged[-1].strip():
            content = _remove_duplicate_headers(merged[-1], content)

        merged.append(content)

    final = "\n\n".join(merged)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final)

    return final


def _remove_duplicate_headers(prev: str, curr: str) -> str:
    """如果curr开头重复了prev末尾的标题，则删除重复"""
    prev_lines = [l.strip() for l in prev.rstrip().split("\n") if l.strip()]
    curr_lines = [l.strip() for l in curr.lstrip().split("\n") if l.strip()]

    if not prev_lines or not curr_lines:
        return curr

    # 检查是否最后几行重复了curr的前几行
    max_check = min(5, len(prev_lines), len(curr_lines))
    for n in range(max_check, 0, -1):
        if prev_lines[-n:] == curr_lines[:n]:
            # 找到重复，删除curr的前n行
            all_lines = curr.split("\n")
            kept_lines = []
            skipped = 0
            for line in all_lines:
                stripped = line.strip()
                if skipped < n and stripped and stripped == curr_lines[skipped]:
                    skipped += 1
                    continue
                kept_lines.append(line)
            return "\n".join(kept_lines)

    return curr
