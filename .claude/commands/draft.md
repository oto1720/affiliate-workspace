---
description: evidence.md を元に記事の初稿を生成する
---

対象記事ディレクトリ「$ARGUMENTS」（例: `articles/001-slug`）の初稿を作成します。

## 事前チェック（必須）

1. `$ARGUMENTS/evidence.md` を読む。
   **空・またはテンプレのままなら、ここで停止**して「一次情報が未記入のため draft を生成できません」と伝える。
   （CLAUDE.md 絶対ルール 1・scaled content abuse 回避）
2. `$ARGUMENTS/brief.md` と `$ARGUMENTS/outline.md` を読む。
3. `knowledge/tone.md`・`knowledge/persona.md`・`knowledge/ng-expressions.md` を読む。

## 執筆

- outline の構成に沿って本文を書く。**AI が骨組み 7 割、体験・数値は evidence.md から引用**する。
- 冒頭に **PR 表記**を入れる（アフィリエイトリンクを含む前提。ステマ規制・景表法）。
- evidence.md にある実測値・スクショ位置・失敗談を該当セクションに埋め込む。
  スクショは `![説明](画像パス)` のプレースホルダで示す。
- `ng-expressions.md` の NG 表現は使わない。効果は断定せず体験ベースで書く。
- 商品スペックは公式サイトの一次情報を出典として付ける。
  不明な数値は本文に「（要確認）」と残し、推測で埋めない。
- AI Overviews で即答される定義説明は最小限にし、比較・判断・体験に文字数を割く。

## 出力

`$ARGUMENTS/draft.md` として保存する。
末尾に「人間が加筆すべき箇所（体験の解像度が足りない部分）」を TODO リストで付ける。
