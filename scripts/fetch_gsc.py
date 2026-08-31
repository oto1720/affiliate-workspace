#!/usr/bin/env python3
"""Google Search Console API からページ×クエリ単位の実績を取得する。

サービスアカウントで認証する。GSC のプロパティに、そのサービスアカウントの
メールアドレスを「フル」または「制限付き」ユーザーとして追加しておくこと。

使い方:
    python scripts/fetch_gsc.py --days 28 --out scripts/output/gsc.csv
"""
import argparse
import csv
import datetime as dt
import os
import sys

from dotenv import load_dotenv

load_dotenv()

GSC_SITE_URL = os.environ.get("GSC_SITE_URL", "")
GSC_CREDENTIALS_PATH = os.environ.get("GSC_CREDENTIALS_PATH", "./credentials.json")
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def build_service():
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    creds = service_account.Credentials.from_service_account_file(
        GSC_CREDENTIALS_PATH, scopes=SCOPES
    )
    return build("searchconsole", "v1", credentials=creds)


def fetch(service, start: str, end: str, dimensions):
    rows = []
    start_row = 0
    while True:
        body = {
            "startDate": start,
            "endDate": end,
            "dimensions": dimensions,
            "rowLimit": 25000,
            "startRow": start_row,
        }
        resp = service.searchanalytics().query(
            siteUrl=GSC_SITE_URL, body=body
        ).execute()
        batch = resp.get("rows", [])
        rows.extend(batch)
        if len(batch) < 25000:
            break
        start_row += 25000
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=28)
    ap.add_argument("--out", default="scripts/output/gsc.csv")
    ap.add_argument("--dimensions", default="page,query",
                    help="カンマ区切り (例: page,query)")
    args = ap.parse_args()

    if not GSC_SITE_URL:
        print("ERROR: .env に GSC_SITE_URL を設定してください。", file=sys.stderr)
        return 1
    if not os.path.exists(GSC_CREDENTIALS_PATH):
        print(f"ERROR: 認証ファイルが見つかりません: {GSC_CREDENTIALS_PATH}",
              file=sys.stderr)
        return 1

    end = dt.date.today() - dt.timedelta(days=3)   # GSC は数日遅延
    start = end - dt.timedelta(days=args.days)
    dimensions = [d.strip() for d in args.dimensions.split(",")]

    service = build_service()
    rows = fetch(service, start.isoformat(), end.isoformat(), dimensions)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(dimensions + ["clicks", "impressions", "ctr", "position"])
        for r in rows:
            keys = r.get("keys", [])
            writer.writerow(keys + [
                r.get("clicks", 0),
                r.get("impressions", 0),
                round(r.get("ctr", 0) * 100, 2),  # % 表記
                round(r.get("position", 0), 1),
            ])

    print(f"{len(rows)} 行を書き出しました: {args.out}")
    print(f"  期間: {start} 〜 {end}")
    print("  → /rewrite-scan でこの CSV を読み、CTR の低い記事を抽出します。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
