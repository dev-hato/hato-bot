# OpenAIのAPIキーを設定する

1. [APIキーの管理画面](https://platform.openai.com/api-keys)でボット用のキーを発行します。
2. 利用するコマンドに必要な権限だけを許可します。[実装](../library/chat_gpt.py)では`chat`がChat Completions、`画像生成`が画像生成APIを呼び出します。
3. 発行したキーを`.env`の`OPENAI_API_KEY`に設定します。

`chat`と`画像生成`は入力内容をOpenAIに送信します。
これらを明示しなくても、[どのコマンドにも一致しない入力](../plugins/analyze.py)は[`chat`として処理](../plugins/hato.py)します。
この場合は、入力の先頭4文字を除いた部分をOpenAIに送信します。
コマンドの入力ミスでも課金される場合があります。ボットを公開する前に利用範囲と料金を確認し、利用者に送信先を知らせてください。

[起動手順に戻る](../README.md)
