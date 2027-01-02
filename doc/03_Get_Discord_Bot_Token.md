# Discordのボットを設定する

1. [Discord Developer Portal](https://discord.com/developers/applications)でアプリケーションを作成します。
2. 「Bot」でトークンを発行し、`.env`の`DISCORD_API_TOKEN`に設定します。
3. 「OAuth2」のURL生成画面で`bot`を選び、チャンネルの閲覧とメッセージ送信を許可します。画像を送る場合はファイル添付も許可します。
4. 生成したURLを開いて利用先のサーバーにボットを招待します。

[起動手順に戻る](../README.md)
