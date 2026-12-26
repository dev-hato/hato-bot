# sudden-deathに共通CIを配布する

hato-botの`develop`を更新すると、[通知ワークフロー](../../.github/workflows/pr-copy-ci-hato-bot.yml)がsudden-deathの同期処理を起動します。
同期先は実行時点の`develop`を取得します。通知のきっかけになったコミットとは異なる場合があります。

## 変更する場所

- 共有する設定ファイルは[ci-sync.json](../../.github/ci-sync.json)の`files`に列挙します。`go tool ghalint`用の`go.mod`と`go.sum`は一緒に更新します。同期先ではモジュール名だけを変更します。
- ワークフローとスクリプトはディレクトリ単位で同期します。hato-bot固有のワークフローは`excludeWorkflows`で除外し、専用スクリプトはパスに`hato_bot`を含めます。
- sudden-death固有のワークフローは`*sudden-death.yml`、スクリプトはパスに`sudden_death`を含めます。`actions.lock`は同期先で生成します。

## 検証する

```sh
node scripts/validate_ci_sync.mjs
node --test
```

設定ファイルの欠落やシンボリックリンクを検出すると、通知用のトークンを発行する前に停止します。
同期方法を変えるときは、先にhato-botで設定を公開してからsudden-deathの読み取り側を更新します。
