from pathlib import Path


def normalize_heading(line: str) -> str:
    return line.strip().lower()


def section_heading(section_name: str) -> str:
    return f"## {section_name}".strip().lower()


def extract_section(markdown: str, section_name: str) -> str:
    lines = markdown.splitlines()
    target = section_heading(section_name)

    start_idx = None

    for idx, line in enumerate(lines):
        if normalize_heading(line) == target:
            start_idx = idx + 1
            break

    if start_idx is None:
        return ""

    end_idx = len(lines)

    for idx in range(start_idx, len(lines)):
        if lines[idx].startswith("## "):
            end_idx = idx
            break

    return "\n".join(lines[start_idx:end_idx]).strip()


def replace_section_text(markdown: str, section_name: str, new_content: str) -> str:
    lines = markdown.splitlines()
    target = section_heading(section_name)

    start_heading_idx = None

    for idx, line in enumerate(lines):
        if normalize_heading(line) == target:
            start_heading_idx = idx
            break

    if start_heading_idx is None:
        suffix = "\n\n" if markdown.strip() else ""
        return markdown.rstrip() + f"{suffix}## {section_name}\n\n{new_content.strip()}\n"

    content_start_idx = start_heading_idx + 1
    end_idx = len(lines)

    for idx in range(content_start_idx, len(lines)):
        if lines[idx].startswith("## "):
            end_idx = idx
            break

    new_lines = (
        lines[:content_start_idx]
        + [""]
        + new_content.strip().splitlines()
        + [""]
        + lines[end_idx:]
    )

    return "\n".join(new_lines).rstrip() + "\n"


def append_to_section(markdown: str, section_name: str, line_to_add: str) -> str:
    current = extract_section(markdown, section_name)

    if current:
        new_content = current.rstrip() + "\n" + line_to_add
    else:
        new_content = line_to_add

    return replace_section_text(markdown, section_name, new_content)


def update_status_line(markdown: str, new_status: str) -> str:
    lines = markdown.splitlines()
    updated = False

    for idx, line in enumerate(lines):
        if line.lower().startswith("status:"):
            lines[idx] = f"Status: {new_status}"
            updated = True
            break

    if not updated:
        lines.insert(0, f"Status: {new_status}")

    return "\n".join(lines).rstrip() + "\n"


def read_markdown_section(path: Path, section_name: str) -> str:
    if not path.exists():
        return ""

    return extract_section(path.read_text(encoding="utf-8"), section_name)


def get_task_lines(markdown: str) -> list[str]:
    plan = extract_section(markdown, "Plano da sessão")
    return [
        line.strip()
        for line in plan.splitlines()
        if line.strip().startswith("- [")
    ]


def get_checked_tasks(markdown: str) -> list[str]:
    return [
        line
        for line in get_task_lines(markdown)
        if line.startswith("- [x]") or line.startswith("- [X]")
    ]


def get_unchecked_tasks(markdown: str) -> list[str]:
    return [
        line
        for line in get_task_lines(markdown)
        if line.startswith("- [ ]")
    ]