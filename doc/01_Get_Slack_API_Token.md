# Slackの認証情報を設定する

1. [Slackのアプリ管理画面](https://api.slack.com/apps)でアプリを作成し、ボットを使うワークスペースを選びます。
2. 「OAuth & Permissions」の「Bot Token Scopes」で、メンション受信に`app_mentions:read`、投稿に`chat:write`を追加します。画像送信に`files:write`、ユーザー情報の取得に`users:read`を追加します。
3. アプリをワークスペースにインストールし、Bot User OAuth Tokenを`.env`の`SLACK_API_TOKEN`に設定します。
4. 「Basic Information」のSigning Secretを`SLACK_SIGNING_SECRET`に設定します。

[起動手順](../README.md)に戻り、ボットを起動します。
Slackからのメンションを受信する場合は[イベントの受信先](02_Setting_to_Event_URL.md)を登録します。
