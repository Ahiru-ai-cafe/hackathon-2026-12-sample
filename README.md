# 三島AIハッカソン 2026（見本の部屋）

> **これは見本です。** 本番の部屋は非公開で、招待された参加者と運営だけが入れます。ここに置いてあるものは、どんなふうに見えるかを知ってもらうための例です。

あひるのAIカフェが開く「三島AIハッカソン」の部屋が、GitHub ではどう見えるかの見本です。

- 案内ページ：https://ahiru-ai-cafe.github.io/hackathon/github/
- 募集ページ：https://ahiru-ai-cafe.github.io/hackathon/
- Day1の教材：https://ahiru-ai-cafe.github.io/hackathon/day1/

## フォルダ

| 場所 | 中身 |
|---|---|
| `apps/mihon/` | 見本のアプリ。本番では `apps/自分のニックネーム/` に作ります |
| `docs/presentation.md` | 発表メモの記入例 |
| [`slides/`](slides/) | 2日間のスライドと、「チャットの次の一歩」（Claude Code・Codex の紹介）のPDF |
| `day1/` | Day1 の教材。学校の画面（`index.html`）、お題01〜12の指示書と完成見本、貼って動かすページ |

## 見本のアプリを動かすには

`apps/mihon/index.html` を開くと、GitHub の画面にはアプリの中身（コード）が表示されます。アプリとして動かすには、緑色の **Code** ボタンから **Download ZIP** でダウンロードし、`index.html` をブラウザで開いてください。

## Day1の教材を試すには

https://ahiru-ai-cafe.github.io/hackathon/day1/ を開きます。スマホでもパソコンでも使えます。

1. 01「みんなの教室」に入り、「梅」の襖を開けて最後まで進めます。AIが書いたコードを「貼って動かすページ」に貼り、動くか確かめます。
2. 「竹」の襖を開け、指示書のURLをAIに渡します。AIが合言葉を答えれば、指示書を最後まで読めています。読めないときは「本文をコピーする」を使います。
3. 02〜12のお部屋から好きなお題を選びます。余裕があれば「松」にも進めます。

本物の名前、連絡先、パスワードは入力しないでください。

## Day1の教材を直すには

| 場所 | 中身 |
|---|---|
| `day1/template-gakkou.html` | 学校の画面（`index.html`）のもと |
| `day1/template.html` | 固定のお題の手順ページ（`tejun.html`）のもと |
| `day1/template-kobetsu.html` | 個別のお題を選ぶページ（`kobetsu.html`）のもと |
| `day1/prompts/`、`day1/kobetsu/` | AIに貼る文章、指示書、松の手がかり |
| `day1/app-note.html`、`day1/code-copy.html` | アプリをすすめる文章、コードをコピーする方法 |
| `day1/tests/` | 自動テスト |

`index.html`、`tejun.html`、`kobetsu.html` は直接直さず、もとのファイルを直してから、`day1` フォルダで次を実行します。

```bash
python3 build.py
python3 -m unittest discover -s tests
```
