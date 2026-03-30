#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
from pathlib import Path


AGENT_DIRS = (
    "academic",
    "design",
    "engineering",
    "game-development",
    "marketing",
    "paid-media",
    "sales",
    "product",
    "project-management",
    "testing",
    "support",
    "spatial-computing",
    "specialized",
)

SOURCE_URL_ROOT = "https://github.com/msitarzewski/agency-agents/blob/main"
MODEL = "gpt-5.4"
MODEL_REASONING_EFFORT = "medium"
SANDBOX_MODE = "workspace-write"


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def normalize_token(token: str) -> str:
    known_upper = {"ai", "api", "cms", "mcp", "qa", "seo", "slo", "sre", "ui", "ux", "xr", "zk"}
    lowered = token.lower()
    if lowered in known_upper:
        return lowered.upper()
    if lowered == "devops":
        return "DevOps"
    if token.isupper() and len(token) <= 5:
        return token
    return token.capitalize()


def strip_control_characters(value: str) -> str:
    return "".join(ch for ch in value if ch in "\n\r\t" or ord(ch) >= 32)


def nickname_candidates(name: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z0-9]+", name)
    if not tokens:
        return ["Agent", "Codex", "Guide"]

    normalized = [normalize_token(token) for token in tokens]
    candidates: list[str] = []

    for candidate in (
        normalized[0],
        normalized[-1],
        "".join(token[0] for token in normalized[:3]).upper(),
        "".join(normalized[:2]),
        "Agent",
        "Guide",
    ):
        if candidate and candidate not in candidates:
            candidates.append(candidate)
        if len(candidates) == 3:
            break

    return candidates


def parse_agent(path: Path) -> tuple[dict[str, str], str] | None:
    text = strip_control_characters(path.read_text(encoding="utf-8")).replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n(.*)\Z", text, re.DOTALL)
    if not match:
        return None

    frontmatter_text, body = match.groups()
    frontmatter: dict[str, str] = {}

    for raw_line in frontmatter_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        frontmatter[key.strip()] = strip_control_characters(value.strip().strip('"').strip("'"))

    if not frontmatter.get("name"):
        return None

    return frontmatter, strip_control_characters(body).strip() + "\n"


def toml_basic_string(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def toml_multiline_literal(value: str) -> str:
    value = value.rstrip("\n")
    return "'''\n" + value + "\n'''"


def build_developer_instructions(meta: dict[str, str], body: str) -> str:
    header_lines = [
        f'You are the Codex adaptation of The Agency agent "{meta["name"]}".',
    ]

    vibe = meta.get("vibe")
    if vibe:
        header_lines.append(f"Core vibe: {vibe}")

    header_lines.extend(
        (
            "Follow the original role, process, and quality bar below while working inside Codex.",
            "Adapt any source-tool-specific steps to equivalent Codex workflows when needed.",
        )
    )

    return "\n".join(header_lines) + "\n\n" + body.rstrip()


def iter_agent_files(source_root: Path) -> list[Path]:
    files: list[Path] = []
    for directory in AGENT_DIRS:
        root = source_root / directory
        if not root.exists():
            continue
        files.extend(sorted(root.rglob("*.md")))
    return files


def output_path_for(source_root: Path, dest_root: Path, source_path: Path, slug: str) -> Path:
    relative_parent = source_path.relative_to(source_root).parent
    return dest_root / relative_parent / f"{slug}.toml"


def write_agent_toml(source_root: Path, dest_root: Path, source_path: Path) -> Path | None:
    parsed = parse_agent(source_path)
    if parsed is None:
        return None

    meta, body = parsed
    slug = slugify(meta["name"])
    agent_name = slug.replace("-", "_")
    nicknames = ", ".join(toml_basic_string(candidate) for candidate in nickname_candidates(meta["name"]))
    developer_instructions = build_developer_instructions(meta, body)
    relative_path = source_path.relative_to(source_root)

    output_path = output_path_for(source_root, dest_root, source_path, slug)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    content = "\n".join(
        [
            f"# Generated from {SOURCE_URL_ROOT}/{relative_path.as_posix()}",
            f"name = {toml_basic_string(agent_name)}",
            f"description = {toml_basic_string(meta.get('description', '').strip())}",
            "",
            f"model = {toml_basic_string(MODEL)}",
            f"model_reasoning_effort = {toml_basic_string(MODEL_REASONING_EFFORT)}",
            f"sandbox_mode = {toml_basic_string(SANDBOX_MODE)}",
            "",
            f"nickname_candidates = [{nicknames}]",
            "",
            f"developer_instructions = {toml_multiline_literal(developer_instructions)}",
            "",
        ]
    )
    output_path.write_text(content, encoding="utf-8")
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert agency-agents markdown files to Codex TOML agent files.")
    parser.add_argument("--source-root", default="/tmp/agency-agents", help="Path to the cloned agency-agents repository.")
    parser.add_argument("--dest-root", default=".", help="Path where generated TOML files should be written.")
    args = parser.parse_args()

    source_root = Path(args.source_root).expanduser().resolve()
    dest_root = Path(args.dest_root).expanduser().resolve()
    dest_root.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    seen_slugs: dict[str, Path] = {}

    for source_path in iter_agent_files(source_root):
        parsed = parse_agent(source_path)
        if parsed is None:
            continue

        slug = slugify(parsed[0]["name"])
        existing = seen_slugs.get(slug)
        if existing is not None:
            raise ValueError(f"Duplicate slug '{slug}' from {existing} and {source_path}")
        seen_slugs[slug] = source_path

        output_path = write_agent_toml(source_root, dest_root, source_path)
        if output_path is not None:
            written.append(output_path)

    print(f"Wrote {len(written)} Codex agent TOML files to {dest_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
