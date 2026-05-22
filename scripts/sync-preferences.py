#!/usr/bin/env python3
"""
将 findings.md 中“开发者信号”小节的内容整理到 developer_preferences.md。

支持两类输入：
1. 简单 bullet：
   - 用户明确要求优先在现有代码上迭代，不要大改架构
2. 结构化 bullet：
   - [confirmed][explicit][project][architecture] 优先在现有代码上迭代而不是重写 | guidance: 先复用现有模式 | evidence: 用户明确要求
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Tuple


SECTION_TITLES = {
    "active_guidance": "## 当前执行指引",
    "confirmed": "## 已确认偏好",
    "approved": "## 已批准模式",
    "rejected": "## 已否定做法",
    "concerns": "## 高频关注点",
    "habits": "## 工作习惯",
    "open_questions": "## 待确认项",
}

TABLE_SCHEMAS = {
    "confirmed": ["偏好", "类别", "强度", "作用域", "证据", "落地指引", "最近确认", "状态"],
    "approved": ["模式", "被认可原因", "证据", "复用指引", "状态"],
    "rejected": ["做法", "被否定原因", "证据", "避免指引", "状态"],
    "concerns": ["关注点", "提及次数", "证据", "行动含义", "状态"],
    "habits": ["习惯", "证据", "置信度", "执行指引", "最近确认", "状态"],
}

CLASSIFICATION_TAGS = {
    "confirmed": "confirmed",
    "preference": "confirmed",
    "approved": "approved",
    "rejected": "rejected",
    "concern": "concerns",
    "habit": "habits",
}

CATEGORY_TAGS = {
    "architecture",
    "workflow",
    "testing",
    "naming",
    "ui",
    "communication",
    "performance",
    "structure",
    "review",
    "scope",
}

STRENGTH_TAGS = {"explicit", "approved", "repeated", "inferred"}
SCOPE_TAGS = {"global", "project", "task"}


@dataclass
class Signal:
    raw: str
    statement: str
    target: str
    category: str = ""
    strength: str = ""
    scope: str = ""
    fields: Dict[str, str] | None = None

    def __post_init__(self) -> None:
        if self.fields is None:
            self.fields = {}


def normalize_key(text: str) -> str:
    value = re.sub(r"[`\s]+", "", text.strip().lower())
    value = re.sub(r"[^\w\u4e00-\u9fff-]+", "", value)
    return value


def split_sections(text: str) -> Dict[str, Tuple[int, int, str]]:
    matches = list(re.finditer(r"^## .+$", text, flags=re.MULTILINE))
    sections: Dict[str, Tuple[int, int, str]] = {}
    for idx, match in enumerate(matches):
        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        title = match.group(0).strip()
        sections[title] = (start, end, text[start:end])
    return sections


def extract_developer_signals(findings_text: str) -> List[str]:
    match = re.search(
        r"^## 开发者信号\s*$([\s\S]*?)(?=^## |\Z)",
        findings_text,
        flags=re.MULTILINE,
    )
    if not match:
        return []

    section_body = match.group(1)
    items: List[str] = []
    current: List[str] = []

    for raw_line in section_body.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()

        if not stripped or stripped.startswith("<!--"):
            continue

        if stripped.startswith("- "):
            if current:
                items.append(" ".join(current).strip())
            current = [stripped[2:].strip()]
            continue

        if current and (line.startswith("  ") or line.startswith("\t")):
            current.append(stripped)

    if current:
        items.append(" ".join(current).strip())

    return [item for item in items if item and item != "-"]


def parse_signal(raw: str) -> Signal:
    working = raw.strip()
    tags: List[str] = []
    while True:
        match = re.match(r"^\[([^\]]+)\]\s*", working)
        if not match:
            break
        tags.append(match.group(1))
        working = working[match.end():]

    parts = [part.strip() for part in working.split("|")]
    statement = parts[0].strip()
    extra_fields: Dict[str, str] = {}
    for part in parts[1:]:
        if ":" in part:
            key, value = part.split(":", 1)
            extra_fields[key.strip().lower()] = value.strip()

    target = ""
    category = ""
    strength = ""
    scope = ""

    for tag in tags:
        lower = tag.strip().lower()
        if lower in CLASSIFICATION_TAGS:
            target = CLASSIFICATION_TAGS[lower]
        elif lower in CATEGORY_TAGS:
            category = lower
        elif lower in STRENGTH_TAGS:
            strength = lower
        elif lower in SCOPE_TAGS:
            scope = lower

    if not category and extra_fields.get("category"):
        category = extra_fields["category"].lower()
    if not strength and extra_fields.get("strength"):
        strength = extra_fields["strength"].lower()
    if not scope and extra_fields.get("scope"):
        scope = extra_fields["scope"].lower()

    lower_statement = statement.lower()
    if not target:
        if any(keyword in statement for keyword in ["优先", "偏好", "习惯", "明确要求", "保持", "沿用"]) and not any(
            keyword in statement for keyword in ["拒绝", "否定"]
        ):
            target = "confirmed"
        elif any(keyword in statement for keyword in ["认可", "接受", "沿用", "继续这样"]) or "approved" in lower_statement:
            target = "approved"
        elif statement.startswith(("不要", "避免", "禁止")) or any(
            keyword in statement for keyword in ["否定", "拒绝", "被否决", "不采纳"]
        ) or "rejected" in lower_statement:
            target = "rejected"
        elif any(keyword in statement for keyword in ["反复", "多次", "重复", "频繁", "高频关注"]) or extra_fields.get("count"):
            target = "concerns"
        elif any(keyword in statement for keyword in ["习惯", "通常", "一贯", "总是"]) or "habit" in lower_statement:
            target = "habits"
        else:
            target = "confirmed"

    if not strength:
        if target == "approved":
            strength = "approved"
        elif target == "concerns":
            strength = "repeated"
        elif target == "habits":
            strength = "inferred"
        else:
            strength = "explicit"

    if not scope:
        scope = "project"

    return Signal(
        raw=raw,
        statement=statement,
        target=target,
        category=category,
        strength=strength,
        scope=scope,
        fields=extra_fields,
    )


def parse_markdown_table(section_text: str) -> List[Dict[str, str]]:
    table_lines = [line for line in section_text.splitlines() if line.strip().startswith("|")]
    if len(table_lines) < 2:
        return []

    headers = [part.strip() for part in table_lines[0].strip().strip("|").split("|")]
    rows: List[Dict[str, str]] = []
    for line in table_lines[2:]:
        values = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(values) != len(headers):
            continue
        row = dict(zip(headers, values))
        if not values or not values[0].strip():
            continue
        rows.append(row)
    return rows


def merge_row(rows: List[Dict[str, str]], row: Dict[str, str], key_column: str) -> List[Dict[str, str]]:
    new_key = normalize_key(row.get(key_column, ""))
    if not new_key:
        return rows

    for existing in rows:
        if normalize_key(existing.get(key_column, "")) == new_key:
            for key, value in row.items():
                if value:
                    existing[key] = value
            return rows

    rows.append(row)
    return rows


def build_row(signal: Signal) -> Dict[str, str]:
    today = signal.fields.get("confirmed") or signal.fields.get("last") or str(date.today())
    evidence = signal.fields.get("evidence", "来自 findings.md 的开发者信号")
    guidance = signal.fields.get("guidance", "")
    why = signal.fields.get("why") or signal.fields.get("reason") or signal.fields.get("rationale") or "由开发者信号自动整理"
    status = signal.fields.get("status", "active")

    if signal.target == "approved":
        return {
            "模式": signal.statement,
            "被认可原因": why,
            "证据": evidence,
            "复用指引": signal.fields.get("reuse") or guidance or "后续遇到类似场景优先复用",
            "状态": status,
        }

    if signal.target == "rejected":
        return {
            "做法": signal.statement,
            "被否定原因": why,
            "证据": evidence,
            "避免指引": signal.fields.get("avoid") or guidance or "后续避免再次采用该做法",
            "状态": status,
        }

    if signal.target == "concerns":
        return {
            "关注点": signal.statement,
            "提及次数": signal.fields.get("count") or signal.fields.get("mentions") or "2+",
            "证据": evidence,
            "行动含义": signal.fields.get("action") or guidance or "后续决策需优先考虑这一点",
            "状态": status,
        }

    if signal.target == "habits":
        return {
            "习惯": signal.statement,
            "证据": evidence,
            "置信度": signal.fields.get("confidence") or ("high" if signal.strength in {"explicit", "approved", "repeated"} else "medium"),
            "执行指引": guidance or "后续相关任务优先按该习惯执行",
            "最近确认": today,
            "状态": status,
        }

    return {
        "偏好": signal.statement,
        "类别": signal.category or signal.fields.get("type") or "workflow",
        "强度": signal.strength or "explicit",
        "作用域": signal.scope or "project",
        "证据": evidence,
        "落地指引": guidance or "后续实现优先遵循该偏好",
        "最近确认": today,
        "状态": status,
    }


def render_table(section_key: str, rows: List[Dict[str, str]]) -> List[str]:
    headers = TABLE_SCHEMAS[section_key]
    lines = [
        "|" + "|".join(headers) + "|",
        "|" + "|".join("---" for _ in headers) + "|",
    ]

    for row in rows:
        values = [row.get(header, "") for header in headers]
        lines.append("|" + "|".join(values) + "|")
    return lines


def refresh_active_guidance(merged: Dict[str, List[Dict[str, str]]]) -> List[str]:
    guidance_items: List[str] = []
    sources = [
        ("confirmed", "落地指引", "偏好"),
        ("approved", "复用指引", "模式"),
        ("rejected", "避免指引", "做法"),
        ("concerns", "行动含义", "关注点"),
        ("habits", "执行指引", "习惯"),
    ]

    for section_key, guidance_key, title_key in sources:
        for row in merged[section_key]:
            if row.get("状态", "active") != "active":
                continue
            title = row.get(title_key, "").strip()
            guidance = row.get(guidance_key, "").strip()
            if title and guidance:
                guidance_items.append(f"- {title}：{guidance}")
            elif title:
                guidance_items.append(f"- {title}")
            if len(guidance_items) >= 5:
                return guidance_items

    return guidance_items or ["- [当前最重要的一条偏好或习惯]"]


def rebuild_preferences_document(original_text: str, merged: Dict[str, List[Dict[str, str]]]) -> str:
    active_guidance = refresh_active_guidance(merged)
    doc_lines = [
        "# 开发者偏好与习惯",
        "<!--",
        "  作用：作为项目开发过程中的长期记忆，记录开发者明确表达、确认接受、",
        "  明确否定、重复强调以及跨会话稳定出现的偏好与习惯。",
        "  原则：只有证据足够强时才写入。弱猜测、一时性选择、没有确认的风格偏好",
        "  不应直接升级为稳定记忆。",
        "-->",
        "",
        "## 当前执行指引",
        "<!--",
        "  这里放“眼下最该影响决策”的 3-5 条指引。",
        "  在做架构调整、方案切换、引入新模式、扩大改动范围之前，先读这一节。",
        "-->",
        *active_guidance,
        "",
        "## 已确认偏好",
        "<!--",
        "  强度可选值：explicit / approved / repeated / inferred",
        "  作用域可选值：global / project / task",
        "-->",
        *render_table("confirmed", merged["confirmed"]),
        "",
        "## 已批准模式",
        "<!-- 记录已经被开发者看过并认可的技术方案、代码模式、组织方式或交互方式。 -->",
        *render_table("approved", merged["approved"]),
        "",
        "## 已否定做法",
        "<!-- 记录被明确否定或纠偏过的做法，避免后面再次走回头路。 -->",
        *render_table("rejected", merged["rejected"]),
        "",
        "## 高频关注点",
        "<!-- 记录反复出现的担忧、边界、质量要求或工作方式要求。 -->",
        *render_table("concerns", merged["concerns"]),
        "",
        "## 工作习惯",
        "<!-- 记录开发者长期稳定的工作方式。 -->",
        *render_table("habits", merged["habits"]),
        "",
        "## 待确认项",
        "<!-- 这里放“有迹象但还不够确定”的偏好。 -->",
        "- [一个值得确认、但暂时不能当成硬规则的偏好]",
        "",
        "## 备注",
        "- 最新、最直接的用户指令优先级最高。",
        "- 如果新偏好与旧偏好冲突，不要静默删除旧条目，而要把旧条目标成 `superseded`。",
        "- 只有被明确表达、认可、否定、重复强调，或跨会话稳定出现的信号，才应写入这里。",
        "- 在做重大实现决策前，先重读本文件。",
    ]
    return "\n".join(doc_lines) + "\n"


def load_existing_preferences(file_path: Path) -> Dict[str, List[Dict[str, str]]]:
    if not file_path.exists():
        return {key: [] for key in TABLE_SCHEMAS}

    content = file_path.read_text(encoding="utf-8")
    sections = split_sections(content)
    mapping = {
        "confirmed": SECTION_TITLES["confirmed"],
        "approved": SECTION_TITLES["approved"],
        "rejected": SECTION_TITLES["rejected"],
        "concerns": SECTION_TITLES["concerns"],
        "habits": SECTION_TITLES["habits"],
    }

    result: Dict[str, List[Dict[str, str]]] = {key: [] for key in TABLE_SCHEMAS}
    for key, title in mapping.items():
        section = sections.get(title)
        if section:
            result[key] = parse_markdown_table(section[2])
    return result


def merge_signals_into_preferences(
    existing: Dict[str, List[Dict[str, str]]],
    signals: List[Signal],
) -> Dict[str, List[Dict[str, str]]]:
    merged = {key: list(rows) for key, rows in existing.items()}
    key_columns = {
        "confirmed": "偏好",
        "approved": "模式",
        "rejected": "做法",
        "concerns": "关注点",
        "habits": "习惯",
    }

    for signal in signals:
        row = build_row(signal)
        section_key = signal.target
        key_column = key_columns[section_key]
        merged[section_key] = merge_row(merged[section_key], row, key_column)

    return merged


def main() -> None:
    parser = argparse.ArgumentParser(description="同步 findings.md 中的开发者信号到 developer_preferences.md")
    parser.add_argument("project_path", nargs="?", default=".", help="项目目录，默认当前目录")
    args = parser.parse_args()

    project_dir = Path(args.project_path).resolve()
    findings_path = project_dir / "findings.md"
    preferences_path = project_dir / "developer_preferences.md"

    if not findings_path.exists():
        raise SystemExit(f"找不到文件：{findings_path}")

    findings_text = findings_path.read_text(encoding="utf-8")
    raw_signals = extract_developer_signals(findings_text)

    if not raw_signals:
        print("未发现可同步的“开发者信号”，无需更新 developer_preferences.md。")
        return

    signals = [parse_signal(item) for item in raw_signals]
    existing = load_existing_preferences(preferences_path)
    merged = merge_signals_into_preferences(existing, signals)
    updated_text = rebuild_preferences_document(
        preferences_path.read_text(encoding="utf-8") if preferences_path.exists() else "",
        merged,
    )
    preferences_path.write_text(updated_text, encoding="utf-8")

    print(f"已同步 {len(signals)} 条开发者信号到 {preferences_path.name}")
    print("建议在继续实施前重读 developer_preferences.md")


if __name__ == "__main__":
    main()
