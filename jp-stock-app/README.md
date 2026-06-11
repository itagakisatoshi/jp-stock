# 日本株 デイトレ情報ダッシュボード(自動更新版)

GitHub Actions が30分おき(平日9:00〜15:00 JST)にYahoo Financeから
日経平均・ウォッチリスト銘柄の最新値を取得し、`index.html` を自動更新・公開します。

## セットアップ手順

1. GitHubで新規リポジトリを作成(例: `jp-stock-dashboard`、Public)
2. このフォルダの中身(`index.html`, `update_dashboard.py`, `requirements.txt`,
   `.github/workflows/update.yml`)をすべてリポジトリにアップロード
   - `.github/workflows/update.yml` のフォルダ構成を保ったままアップロードしてください
3. リポジトリの **Settings → Actions → General → Workflow permissions** で
   「Read and write permissions」を選択して保存(自動コミットに必要)
4. リポジトリの **Settings → Pages → Source** を
   「Deploy from a branch」、Branch を「main / (root)」に設定
5. **Actions** タブ → 「Update JP Stock Dashboard」→ 「Run workflow」で手動実行して動作確認
6. 数分後 `https://(ユーザー名).github.io/(リポジトリ名)/` でアクセス可能に
   (iPhoneのSafariでもOK。ホーム画面に追加するとアプリのように使えます)

## 自動更新の仕組み

- 平日 9:00〜15:00 JST に30分おきに実行(`cron: */30 0-6 * * 1-5`)
- 日経平均(^N225)とウォッチリスト銘柄の現在値・前日比を取得して
  「ライブウォッチリスト」セクションを書き換え、自動コミット&プッシュ

## 値上がり率上位・ニュース・新規GC/DC銘柄について

これらは市場全体のスクリーニングが必要で、無料APIだけでは自動化が難しいため、
このスクリプトの対象外です。引き続きCoworkチャットで
「ダッシュボードを更新して」と伝えれば、Claudeが調査して
最新の銘柄情報をお届けします(その内容を手動でこのページに反映することも可能)。

## ウォッチリストの編集

`update_dashboard.py` 内の `WATCHLIST` リストに `(証券コード, 銘柄名, メモ)` を
追加・削除するだけです。
