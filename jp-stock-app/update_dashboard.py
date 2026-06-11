#!/usr/bin/env python3
"""
日本株 デイトレ情報ダッシュボード - 自動更新スクリプト

Yahoo Finance (yfinance) からウォッチリスト銘柄と日経平均の最新値を取得し、
index.html を再生成する。GitHub Actions 等、インターネットに自由に
アクセスできる環境での定期実行を想定。
"""

import datetime as dt
from zoneinfo import ZoneInfo

import yfinance as yf

# ウォッチリスト: (証券コード, 銘柄名, メモ)
WATCHLIST = [
    ("7453", "良品計画", "GC(直近)"),
    ("9602", "東宝", "GC(直近)"),
    ("4452", "花王", "GC(直近)"),
    ("7581", "サイゼリヤ", "GC(直近)"),
    ("9143", "SGホールディングス", "GC(直近)"),
    ("2501", "サッポロHD", "GC(直近)"),
    ("5802", "住友電気工業", "DC(直近)"),
    ("7220", "武蔵精密工業", "DC(直近)"),
    ("6920", "レーザーテック", "DC(直近)"),
    ("6526", "ソシオネクスト", "DC(直近)"),
    ("6501", "日立製作所", "DC(直近)"),
    ("6326", "クボタ", "DC(直近)"),
    ("7269", "スズキ", "DC(直近)"),
    ("1605", "INPEX", "原油・資源関連"),
    ("2802", "味の素", "半導体材料関連"),
    ("7911", "TOPPAN", "半導体製造装置関連"),
    ("5032", "ANYCOLOR", "決算/材料株"),
    ("8035", "東京エレクトロン", "値上がり寄与度上位"),
]

JST = ZoneInfo("Asia/Tokyo")


def fetch_quote(ticker: str):
    """直近2営業日の終値から現在値・前日比・騰落率を計算する"""
    t = yf.Ticker(ticker)
    hist = t.history(period="5d")
    if len(hist) < 2:
        return None
    prev_close = float(hist["Close"].iloc[-2])
    last = float(hist["Close"].iloc[-1])
    chg = last - prev_close
    pct = chg / prev_close * 100 if prev_close else 0.0
    return {"price": last, "chg": chg, "pct": pct}


def fmt_num(x: float, digits: int = 2) -> str:
    return f"{x:,.{digits}f}"


def fmt_change(chg: float, pct: float) -> str:
    sign = "+" if chg >= 0 else ""
    cls = "up" if chg >= 0 else "down"
    return f'<span class="change {cls}">{sign}{fmt_num(chg)} ({sign}{fmt_num(pct)}%)</span>'


def row_html(code, name, memo, q):
    if q is None:
        return (
            f"<tr><td>{name} ({code})</td><td colspan='2'>取得失敗</td>"
            f"<td>{memo}</td></tr>"
        )
    chg_cls = "up" if q["chg"] >= 0 else "down"
    sign = "+" if q["chg"] >= 0 else ""
    return (
        f"<tr><td>{name} ({code})</td>"
        f"<td class='num'>{fmt_num(q['price'])}</td>"
        f"<td class='num change {chg_cls}'>{sign}{fmt_num(q['chg'])} ({sign}{fmt_num(q['pct'])}%)</td>"
        f"<td>{memo}</td></tr>"
    )


def build_html(now: dt.datetime, nikkei, watch_rows: str) -> str:
    updated = now.strftime("%Y年%m月%d日(%a) %H:%M JST")
    nikkei_block = (
        f'<div class="nikkei">日経平均 {fmt_num(nikkei["price"])}円 '
        f'{fmt_change(nikkei["chg"], nikkei["pct"])}</div>'
        if nikkei
        else '<div class="nikkei">日経平均 データ取得失敗</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="日本株ダッシュボード">
<title>日本株 デイトレ情報ダッシュボード</title>
<link rel="apple-touch-icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' rx='20' fill='%233c3489'/%3E%3Ctext x='50' y='62' font-size='44' fill='white' text-anchor='middle' font-family='sans-serif' font-weight='bold'%3E株%3C/text%3E%3C/svg%3E">
<style>
:root {{ color-scheme: light; }}
* {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
html, body {{ margin: 0; padding: 0; }}
body {{
  font-family: -apple-system, BlinkMacSystemFont, "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
  background: #f7f6f2;
  color: #2c2c2a;
  font-size: 16px;
  line-height: 1.65;
  padding: 16px 14px calc(env(safe-area-inset-bottom) + 24px);
  -webkit-text-size-adjust: 100%;
}}
.container {{ max-width: 720px; margin: 0 auto; }}
header {{ margin-bottom: 16px; padding-top: env(safe-area-inset-top); }}
h1 {{ font-size: 19px; font-weight: 600; margin: 0 0 4px; }}
.updated {{ font-size: 12px; color: #75746e; }}
.market-summary {{
  background: #fff;
  border: 1px solid #e3e1d8;
  border-radius: 14px;
  padding: 14px 16px;
  margin-bottom: 16px;
}}
.market-summary .nikkei {{ font-size: 22px; font-weight: 600; }}
.change.up {{ color: #3b6d11; }}
.change.down {{ color: #a32d2d; }}
section {{
  background: #fff;
  border: 1px solid #e3e1d8;
  border-radius: 14px;
  padding: 14px 16px;
  margin-bottom: 14px;
}}
h2 {{
  font-size: 15px;
  font-weight: 600;
  margin: 0 0 10px;
  display: flex;
  align-items: center;
  gap: 8px;
}}
h2 .badge {{
  font-size: 11px;
  font-weight: 500;
  background: #eeedfe;
  color: #3c3489;
  padding: 2px 8px;
  border-radius: 6px;
}}
.table-wrap {{ overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 0 -4px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; min-width: 480px; }}
th, td {{ text-align: left; padding: 7px 8px; border-bottom: 1px solid #ece9e0; white-space: nowrap; }}
td:last-child, th:last-child {{ white-space: normal; }}
th {{ color: #75746e; font-weight: 500; font-size: 11px; }}
td.num {{ text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }}
p.note {{ font-size: 13px; color: #444441; margin: 6px 0; }}
.refresh-box {{
  background: #eef6ff;
  border: 1px solid #d6e8fb;
  border-radius: 14px;
  padding: 14px 16px;
  font-size: 13px;
  color: #0c447c;
}}
footer {{
  font-size: 11px;
  color: #a8a69c;
  text-align: center;
  margin-top: 20px;
  padding-bottom: 12px;
}}
</style>
</head>
<body>
<div class="container">

<header>
  <h1>日本株 デイトレ情報ダッシュボード</h1>
  <div class="updated">最終更新: {updated} (GitHub Actions 自動更新)</div>
</header>

<div class="market-summary">
  {nikkei_block}
  <p class="note">日経平均は Yahoo Finance (^N225) の直近終値ベース。取引時間中は約30分おきに自動更新されます。</p>
</div>

<section>
  <h2>ライブウォッチリスト <span class="badge">自動更新</span></h2>
  <div class="table-wrap">
  <table>
    <tr><th>銘柄</th><th class="num">株価</th><th class="num">前日比</th><th>メモ</th></tr>
    {watch_rows}
  </table>
  </div>
  <p class="note">メモのGC/DCは2026年6月11日時点のClaude調査結果です。値上がり率上位・ニュース材料株・新規のGC/DCスクリーニングは、Coworkチャットで「ダッシュボードを更新して」と伝えると最新の調査結果に置き換えられます。</p>
</section>

<div class="refresh-box">
  このセクションはGitHub Actionsが自動取得した最新の株価です。ウォッチリストの銘柄を増減したい場合は update_dashboard.py の WATCHLIST を編集してください。
</div>

<footer>
  本ページは情報提供を目的としたものであり、投資助言ではありません。最終的な投資判断はご自身の責任で行ってください。<br>
  データ出典: Yahoo Finance (yfinance)
</footer>

</div>
</body>
</html>
"""


def main():
    now = dt.datetime.now(JST)
    nikkei = fetch_quote("^N225")

    rows = []
    for code, name, memo in WATCHLIST:
        q = fetch_quote(f"{code}.T")
        rows.append(row_html(code, name, memo, q))

    html = build_html(now, nikkei, "\n    ".join(rows))

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    print("index.html updated:", now.isoformat())


if __name__ == "__main__":
    main()
