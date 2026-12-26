# Slackのイベントを受け取る

[Slackの認証情報](01_Get_Slack_API_Token.md)を設定し、ボットを起動してから作業します。
現在の`develop`では、イベントを受信しても[新規メンションの処理](../run.py)がデータベースの操作中に止まり、返信できません。
[HTTP経由の動作確認](../README.md)にはイベントを登録する必要はありません。

1. [イベント受信処理](../run.py)の`POST /slack/events`に外部からHTTPSで接続できるようにします。
   [ngrok](https://ngrok.com/)などを使う場合も、ローカル確認用の経路を含むポート全体の公開は避けてください。
2. [アプリ管理画面](https://api.slack.com/apps)で「Event Subscriptions」を有効にします。
3. 「Request URL」に`https://example.com/slack/events`のように、公開先のURLとパスを入力します。
4. 受信先URLの検証結果が「Verified」になったら「Subscribe to bot events」に`app_mention`を追加し、変更を保存します。
5. 対象のチャンネルにボットを招待します。
