#!/usr/bin/env python3
"""Auto-translate Chinese Jekyll posts and projects into English.

Uses GitHub Models API (free with GITHUB_TOKEN in GitHub Actions) or any
OpenAI-compatible endpoint configured via environment variables:
  - GITHUB_TOKEN or TRANSLATE_API_KEY
  - TRANSLATE_API_URL (default: https://models.github.ai/inference/chat/completions)
  - TRANSLATE_MODEL   (default: openai/gpt-4o-mini)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CATEGORY_MAP = {
    "嵌入式Linux驱动": "Embedded Linux Driver",
    "嵌入式Linux应用": "Embedded Linux",
    "音视频学习": "Audio & Video",
    "技术栈扩展": "Tech Stack",
    "工程笔记": "Engineering Notes",
}

API_URL = os.environ.get(
    "TRANSLATE_API_URL", "https://models.github.ai/inference/chat/completions"
)
MODEL = os.environ.get("TRANSLATE_MODEL", "openai/gpt-4o-mini")


def split_front_matter(text: str) -> tuple[str, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not match:
        return "", text
    return match.group(1), match.group(2)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def get_fm_field(fm: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", fm, re.M)
    return m.group(1).strip().strip('"').strip("'") if m else ""


def ensure_alt_url(path: Path, alt_url: str) -> bool:
    txt = path.read_text(encoding="utf-8")
    fm, body = split_front_matter(txt)
    if not fm or re.search(r"^alt_url:", fm, re.M):
        return False
    new_txt = f"---\n{fm}\nalt_url: {alt_url}\n---\n{body}"
    path.write_text(new_txt, encoding="utf-8", newline="\n")
    return True


def post_urls(filename: str) -> tuple[str, str]:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.md$", filename)
    if not m:
        slug = filename[:-3]
        return f"/posts/{slug}/", f"/en/posts/{slug}/"
    y, mo, d, slug = m.groups()
    return f"/posts/{y}/{mo}/{d}/{slug}/", f"/en/posts/{y}/{mo}/{d}/{slug}/"


def call_llm(system_prompt: str, user_prompt: str, token: str) -> str:
    payload = {
        "model": MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()


def translate_markdown(source_text: str, kind: str, zh_url: str, src_hash: str, token: str) -> str:
    cat_rules = ", ".join(f"{k} -> {v}" for k, v in CATEGORY_MAP.items())
    system_prompt = (
        "You are a technical translator specializing in Embedded Linux, C/C++, CMake, "
        "hardware DIY, and PCB/schematic documentation. Translate the given Jekyll Markdown "
        "document from Chinese into clear, natural, idiomatic technical English.\n"
        "Strict rules:\n"
        "1. Output ONLY the complete translated Markdown document including YAML front matter "
        "(wrapped in --- ... ---). Do NOT wrap the output in markdown code fences.\n"
        "2. Preserve all code blocks, shell commands, variable names, file paths, image URLs, "
        "and external links exactly as-is (only translate Chinese comments inside code if helpful).\n"
        "3. In YAML front matter: translate title, excerpt, description, and tags into English. "
        f"Map categories using: {cat_rules}. Keep date, stack, icon, image, link, and name intact.\n"
        f"4. Ensure front matter includes exactly:\nalt_url: {zh_url}\nsource_hash: {src_hash}\n"
        "5. Do NOT include lang or permalink in front matter (handled by _config.yml defaults)."
    )
    user_prompt = f"Document type: {kind}\n\n{source_text}"
    result = call_llm(system_prompt, user_prompt, token)
    result = re.sub(r"^```(?:markdown|md)?\s*\n", "", result)
    result = re.sub(r"\n```\s*$", "", result)
    out_fm, out_body = split_front_matter(result)
    if out_fm:
        if not re.search(r"^alt_url:", out_fm, re.M):
            out_fm += f"\nalt_url: {zh_url}"
        if not re.search(r"^source_hash:", out_fm, re.M):
            out_fm += f"\nsource_hash: {src_hash}"
        result = f"---\n{out_fm}\n---\n{out_body}"
    return result.rstrip() + "\n"


def process_pairs(dry_run: bool, force: bool) -> int:
    token = os.environ.get("TRANSLATE_API_KEY") or os.environ.get("GITHUB_TOKEN") or ""
    tasks: list[tuple[Path, Path, str, str, str]] = []

    for zh_post in sorted((ROOT / "_posts").glob("*.md")):
        zh_url, en_url = post_urls(zh_post.name)
        en_post = ROOT / "_posts/en" / zh_post.name
        tasks.append((zh_post, en_post, "post", zh_url, en_url))

    for zh_proj in sorted((ROOT / "_projects").glob("*.md")):
        slug = zh_proj.stem
        zh_url, en_url = f"/projects/{slug}/", f"/en/projects/{slug}/"
        en_proj = ROOT / "_projects_en" / zh_proj.name
        tasks.append((zh_proj, en_proj, "project", zh_url, en_url))

    changed = 0
    for src, dst, kind, zh_url, en_url in tasks:
        src_text = src.read_text(encoding="utf-8")
        src_hash = sha256_text(src_text)

        if dst.exists() and not force:
            dst_fm, _ = split_front_matter(dst.read_text(encoding="utf-8"))
            if get_fm_field(dst_fm, "lock_translation").lower() == "true":
                print(f"[SKIP locked] {src.relative_to(ROOT)}")
                continue
            existing_hash = get_fm_field(dst_fm, "source_hash")
            if existing_hash == src_hash:
                print(f"[UP-TO-DATE]  {src.relative_to(ROOT)}")
                continue
            if not existing_hash:
                print(f"[STAMP HASH]  {dst.relative_to(ROOT)}")
                if not dry_run:
                    _, dst_body = split_front_matter(dst.read_text(encoding="utf-8"))
                    dst.write_text(
                        f"---\n{dst_fm}\nsource_hash: {src_hash}\n---\n{dst_body}",
                        encoding="utf-8",
                        newline="\n",
                    )
                    changed += 1
                continue

        print(f"[TRANSLATE]   {src.relative_to(ROOT)} -> {dst.relative_to(ROOT)}")
        if dry_run:
            continue
        if not token:
            print("ERROR: Set GITHUB_TOKEN or TRANSLATE_API_KEY to translate.", file=sys.stderr)
            return 1

        if ensure_alt_url(src, en_url):
            src_text = src.read_text(encoding="utf-8")
            src_hash = sha256_text(src_text)

        translated = translate_markdown(src_text, kind, zh_url, src_hash, token)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(translated, encoding="utf-8", newline="\n")
        changed += 1

    print(f"Done. Files updated: {changed}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-translate Chinese Jekyll content to English.")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be translated without API calls.")
    parser.add_argument("--force", action="store_true", help="Retranslate even if English file already exists.")
    args = parser.parse_args()
    return process_pairs(dry_run=args.dry_run, force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
