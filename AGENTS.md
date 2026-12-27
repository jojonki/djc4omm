# Agent handoff

README.md を最初に読む。寸法と決めた理由は docs/design.md。

- **djc4omm v1 は完成し、実機で動作確認済み（2026-12-25）。** マイコン台の新しい形とケーブルホルダー（2026-12-27）は、印刷しての確認がまだ。One More Mix の非公式の自作コントローラー。
- パーツは docs/images/parts.png の名前で呼ぶ（プラッター・溝プレート・プラッター受け・リング・ナット・スタンド・ボタン台・ボタンカバー・マイコン台・ケーブルホルダー）。
- 印刷用の3MFは models/v1/djc4omm-v1.3mf の1つだけ。似た3MFを増やさない。
- はめ合いの寸法は実物で確認した値。変えるときは、どの版とどの寸法を試したかを docs/design.md に記録する。
- ユーザーは図での説明を求めている。形や配線を変えたら tools/ のスクリプトで図も作り直す。
- 文書は日本語が正。README.md・docs/・firmware/README.md を変えたら、英語版（README.en.md・docs/en/・firmware/README.en.md）も合わせる。英語の図は tools/figures.py と tools/wiring.py に `--en` を付けて作り、訳は tools/en.py に足す。
- 資料の価格は2026-12-25の調査。必要になったら調べ直す。
- archive/ は、使わなかった試作（エンコーダー版、試験片など）と古い記録。gitの対象外なので、ほかの文書からリンクしない。
