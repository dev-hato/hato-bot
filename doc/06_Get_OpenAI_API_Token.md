# OpenAIのAPIキーを設定する

1. [APIキーの管理画面](https://platform.openai.com/api-keys)でボット用のキーを発行します。
2. 利用するコマンドに必要な権限だけを許可します。[実装](../library/chat_gpt.py)では`chat`がChat Completions、`画像生成`が画像生成APIを呼び出します。
3. 発行したキーを`.env`の`OPENAI_API_KEY`に設定します。

これらのコマンドは入力をOpenAIに送信します。ボットを公開する前に利用範囲と料金を確認してください。

[起動手順に戻る](../README.md)
