---
description: 記事を WordPress に下書き投稿する
---

対象記事ディレクトリ「$ARGUMENTS」の `final.md`（無ければ `draft.md`）を WordPress に**下書き**投稿します。

## 事前チェック（必須）

1. 冒頭に PR 表記があるか確認する。無ければ投稿せず警告する。
2. 直近で `/legal-check` を通しているか確認する（未実施なら実施を促す）。
3. `articles/*/evidence.md` が記入済みか確認する。

## 手順

1. 原稿から以下のメタ情報を組み立てる
   - タイトル / slug / メタディスクリプション（120〜140 字目安）
   - 内部リンク候補（`articles/` 内の関連記事を提案）
   - アイキャッチ・本文画像のプレースホルダ一覧
2. `scripts/publish_wp.py` を呼び出して **status=draft** で投稿する。
   ```bash
   python scripts/publish_wp.py --file "$ARGUMENTS/final.md" --status draft
   ```
3. 返ってきた下書きの編集 URL を表示する。

## 絶対ルール

- **status は必ず draft**。`publish` / 自動公開は禁止（CLAUDE.md 絶対ルール 5）。
- 画像の alt・内部リンクの最終確認は WordPress 管理画面で人間が行う前提で伝える。
