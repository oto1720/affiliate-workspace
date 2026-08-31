#!/usr/bin/env python3
"""ASP の成果データを取得する（スケルトン）。

ASP によって API の有無・認証方式・レスポンス形式が大きく異なる。
API が無い ASP は「管理画面から CSV を手動エクスポート → このスクリプトで正規化」
という運用でも十分回る。まずは正規化フォーマットだけ固定しておく。

正規化フォーマット（出力 CSV の列）:
    date, asp, program, clicks, conversions, reward, status

使い方:
    # API 連携する場合（各 ASP に合わせて fetch_* を実装）
    python scripts/fetch_asp.py --out scripts/output/asp.csv

    # 手動エクスポートした CSV を正規化する場合
    python scripts/fetch_asp.py --normalize path/to/raw.csv --out scripts/output/asp.csv
"""
import argparse
import csv
import os
import sys

from dotenv import load_dotenv

load_dotenv()

ASP_NAME = os.environ.get("ASP_NAME", "")
ASP_API_KEY = os.environ.get("ASP_API_KEY", "")
ASP_API_SECRET = os.environ.get("ASP_API_SECRET", "")

FIELDS = ["date", "asp", "program", "clicks", "conversions", "reward", "status"]


def fetch_via_api():
    """各 ASP の API に合わせて実装する。

    TODO: 利用中の ASP（例: A8.net / もしもアフィリエイト / バリューコマース等）
    のドキュメントに従って実装する。多くはエンドポイント・認証方式・レート制限が異なる。
    ここでは未実装であることを明示して終了する。
    """
    raise NotImplementedError(
        "ASP API 連携は未実装です。利用中の ASP に合わせて fetch_via_api() を実装するか、"
        "--normalize で手動エクスポート CSV を渡してください。"
    )


def normalize_csv(src_path: str):
    """ASP からエクスポートした生 CSV を正規化フォーマットに変換する。

    列名は ASP ごとに違うため、下の COLUMN_MAP を実データに合わせて調整する。
    """
    COLUMN_MAP = {
        # 正規化名: 生CSVの想定列名（実データに合わせて書き換える）
        "date": "発生日",
        "program": "プログラム名",
        "clicks": "クリック数",
        "conversions": "成果件数",
        "reward": "報酬額",
        "status": "承認状況",
    }
    out = []
    with open(src_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            out.append({
                "date": row.get(COLUMN_MAP["date"], ""),
                "asp": ASP_NAME or "unknown",
                "program": row.get(COLUMN_MAP["program"], ""),
                "clicks": row.get(COLUMN_MAP["clicks"], ""),
                "conversions": row.get(COLUMN_MAP["conversions"], ""),
                "reward": row.get(COLUMN_MAP["reward"], ""),
                "status": row.get(COLUMN_MAP["status"], ""),
            })
    return out


def write_csv(rows, out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--normalize", help="ASP からエクスポートした生 CSV のパス")
    ap.add_argument("--out", default="scripts/output/asp.csv")
    args = ap.parse_args()

    if args.normalize:
        rows = normalize_csv(args.normalize)
    else:
        try:
            rows = fetch_via_api()
        except NotImplementedError as e:
            print(f"INFO: {e}", file=sys.stderr)
            return 1

    write_csv(rows, args.out)
    print(f"{len(rows)} 行を書き出しました: {args.out}")
    print("  → /rewrite-scan で GSC の CTR と併せて CV まで確認します。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
