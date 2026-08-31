#!/usr/bin/env python3
"""WordPress REST API で記事を下書き投稿する。

認証はアプリケーションパスワード（Basic 認証）を使う。
CLAUDE.md の絶対ルールにより status は既定で draft。自動公開はしない。

使い方:
    python scripts/publish_wp.py --file articles/001-slug/final.md --status draft
"""
import argparse
import os
import re
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

WP_BASE_URL = os.environ.get("WP_BASE_URL", "").rstrip("/")
WP_USERNAME = os.environ.get("WP_USERNAME", "")
WP_APP_PASSWORD = os.environ.get("WP_APP_PASSWORD", "")

PR_MARKERS = ("PR", "広告", "プロモーション")


def parse_markdown(path: str):
    """先頭 H1 をタイトル、残りを本文として返す。HTML コメントは除去。"""
    with open(path, encoding="utf-8") as f:
        text = f.read()

    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).strip()

    title = None
    body_lines = []
    for line in text.splitlines():
        if title is None and line.startswith("# "):
            title = line[2:].strip()
            continue
        body_lines.append(line)

    body = "\n".join(body_lines).strip()
    return title, body, text


def has_pr_disclosure(full_text: str) -> bool:
    head = full_text[:400]
    return any(marker in head for marker in PR_MARKERS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="投稿する Markdown ファイル")
    ap.add_argument("--status", default="draft", choices=["draft"],
                    help="draft のみ許可（自動公開は禁止）")
    ap.add_argument("--allow-no-pr", action="store_true",
                    help="PR 表記チェックを無視する（非推奨）")
    args = ap.parse_args()

    if not (WP_BASE_URL and WP_USERNAME and WP_APP_PASSWORD):
        print("ERROR: .env に WP_BASE_URL / WP_USERNAME / WP_APP_PASSWORD を設定してください。",
              file=sys.stderr)
        return 1

    title, body, full_text = parse_markdown(args.file)
    if not title:
        print("ERROR: 先頭に H1（# タイトル）が見つかりません。", file=sys.stderr)
        return 1

    if not has_pr_disclosure(full_text) and not args.allow_no_pr:
        print("ERROR: 冒頭に PR 表記がありません（ステマ規制・景表法）。"
              "修正するか --allow-no-pr を付けてください。", file=sys.stderr)
        return 1

    endpoint = f"{WP_BASE_URL}/wp-json/wp/v2/posts"
    payload = {
        "title": title,
        "content": body,
        "status": "draft",  # 絶対に draft 固定
    }

    resp = requests.post(
        endpoint,
        json=payload,
        auth=(WP_USERNAME, WP_APP_PASSWORD),
        timeout=30,
    )

    if resp.status_code not in (200, 201):
        print(f"ERROR: 投稿に失敗しました ({resp.status_code}): {resp.text}",
              file=sys.stderr)
        return 1

    data = resp.json()
    post_id = data.get("id")
    edit_url = f"{WP_BASE_URL}/wp-admin/post.php?post={post_id}&action=edit"
    print("下書きを作成しました。")
    print(f"  post_id : {post_id}")
    print(f"  編集URL : {edit_url}")
    print("  ※ 画像 alt・内部リンク・最終法務確認は管理画面で人間が行ってください。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
