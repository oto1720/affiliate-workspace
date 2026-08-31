# affiliate-workspace

アフィリエイトメディアの制作・運用を半自動化するための Claude Code ワークスペース。

**方針:** 記事の自動量産はしない。AI に任せるのは「執筆以外の全工程」で、
一次情報（実際に使う・測る・撮る）だけは人間が担う。
1 記事あたりの制作時間を 8 時間 → 2 時間に落とすことを目標にする。

## セットアップ

```bash
# 1. 依存パッケージ
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 認証情報
cp .env.example .env
# .env を編集して各種キー・トークンを入力
```

## ディレクトリ構成

```
affiliate-workspace/
├── CLAUDE.md                 # 全体ルール（最重要）
├── .claude/commands/         # スラッシュコマンド
├── knowledge/                # 読者・文体・NG表現・商材の一次情報
├── keywords/keyword-map.csv  # KW一覧＋ステータス管理
├── articles/                 # 記事（_template を複製して連番で作る）
└── scripts/                  # GSC / ASP / WordPress 連携スクリプト
```

## スラッシュコマンド

| コマンド | 役割 |
| --- | --- |
| `/research <KW>` | 上位調査・競合分析・不足論点の洗い出し |
| `/outline <KW>` | 検索意図を整理し構成案 + evidence テンプレを生成 |
| `/draft <dir>` | evidence.md を読ませて初稿を生成 |
| `/legal-check <dir>` | 薬機法・景表法・ステマ規制の一次スクリーニング |
| `/publish <dir>` | WordPress に下書き投稿 |
| `/rewrite-scan` | GSC から CTR の低い記事を抽出 |

## 4週間導入プラン

- **Week 1:** ドメイン / WordPress / ASP 登録、`knowledge/` を埋める
- **Week 2:** `/research` `/outline` で 10 本分の構成を一気に作る
- **Week 3:** 商品を使い evidence.md を書く → `/draft` → 加筆 → `/legal-check` → `/publish`
- **Week 4:** GSC を繋ぎ `/rewrite-scan` で毎週リライト候補を抽出

詳細なルールは [CLAUDE.md](./CLAUDE.md) を参照。
