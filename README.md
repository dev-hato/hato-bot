# 鳩bot

![pr-test](https://github.com/dev-hato/hato-bot/workflows/pr-test/badge.svg)

Slack、Discord、Misskeyで使えるボットです。
ボットにメンションを付けて`amesh 東京`と送ると雨雲の画像が、`eq`と送ると最新の地震情報が届きます。
`help`でコマンド一覧を確認できます。

![鳩botへのメンションと応答例](doc/img/hato-bot-run-1.png)

## 初期設定

以下は開発版の`develop`で起動・開発する手順です。
安定版を使う場合は[`master`の手順](https://github.com/dev-hato/hato-bot/blob/master/README.md)を参照してください。

Docker Composeが使える環境でリポジトリを取得します。
[Dockerfile](Dockerfile)がコミット情報を埋め込むため、ビルドには`.git`を含む作業ツリーを使います。

```sh
git clone -b develop https://github.com/dev-hato/hato-bot.git
cd hato-bot
cp .env.example .env
```

[.env.example](.env.example)から作った`.env`に、利用するサービスの設定を書き込みます。
[設定の読み込み](slackbot_settings.py)はモードを選ぶ前に行うため、使わないサービスの項目も空のまま残してください。

- Slackは`MODE`を空にして、[ボットトークンと署名用シークレット](doc/01_Get_Slack_API_Token.md)を設定します。
- Discordは`MODE=discord`にして、[ボットトークン](doc/03_Get_Discord_Bot_Token.md)を設定します。
- Misskeyは`MODE=misskey`にして、[ホスト名とアクセストークン](doc/04_Get_Misskey_Access_Token.md)を設定します。

地名や郵便番号の検索には[Yahoo! JAPANのClient ID](doc/05_Get_Yahoo_API_Token.md)、`chat`と`画像生成`には[OpenAIのAPIキー](doc/06_Get_OpenAI_API_Token.md)を用意します。
`.env`に記入した認証情報は共有しないでください。

## ローカルで起動する

[Compose](docker-compose.yml)はどのモードでもPostgreSQLを起動します。
ローカルでは`DATABASE_URL`にサンプルの接続先を使えます。
既定ではホストの3000番と5432番ポートを公開するため、外部から接続できない環境で実行してください。

```sh
export TAG_NAME=local
docker compose up --build -d --wait
docker compose logs -f hato-bot
```

Slackでは起動後に[イベントの受信先](doc/02_Setting_to_Event_URL.md)を登録します。
DiscordとMisskeyはボットから接続するため、この登録は不要です。
動作確認はボットにメンションを付けて`ping`と送り、`PONG`と返ることを確認します。

コードや`.env`の変更を反映するには、もう一度`docker compose up --build -d --wait`を実行します。
停止するには同じ`TAG_NAME`を設定した状態で`docker compose down`を実行します。

### Slackモードの動作を確認する

次のコマンドでは応答をHTTPで受け取れます。Slackには投稿しません。

```sh
curl -H 'Content-Type: application/json' -d '{"message":"ping"}' http://localhost:3000/healthcheck
```

Slackに投稿する場合は、起動中のコンテナで[投稿スクリプト](post_command.py)を実行します。
チャンネルIDとユーザーIDは実際の値に置き換えてください。

```sh
TAG_NAME=local docker compose exec hato-bot uv run post_command.py --channel C0123A4B5C6 --user U012A34BCDE ping
```

## Fly.ioに初めてデプロイする

[Fly.io](https://fly.io/dashboard/)でアカウントと課金設定を確認し、`fly`コマンドでログインします。
Docker Composeと[yq](https://github.com/mikefarah/yq)も必要です。

1. [fly.template.toml](fly.template.toml)を`fly.toml`にコピーし、アプリ名とリージョンを設定します。
2. `.env`を確認します。[デプロイスクリプト](flyio_deploy.sh)は`DATABASE_URL`を除く値をシークレットに登録し、アプリとPostgreSQLを新規作成します。料金を事前に確認してください。
3. 公開する経路を確認します。Slackのイベント受信に必要なのは`/slack/events`です。[ローカル確認用の経路](run.py)を外部から呼び出せないようにします。
4. スクリプトは[`docker compose images`](https://docs.docker.com/reference/cli/docker/compose/images/)で作成済みのコンテナからイメージIDを取得します。リポジトリのルートで、ブランチ名をタグにしてコンテナを作成してからデプロイします。

   ```sh
   export TAG_NAME=develop
   docker compose create --build hato-bot
   ./flyio_deploy.sh
   ```

## 開発と検証

開発用にコード変更を監視するには、通常の起動コマンドの代わりに次を使います。

```sh
TAG_NAME=local docker compose -f docker-compose.yml -f dev.base.docker-compose.yml -f dev.docker-compose.yml up --build --watch
```

ローカルでテストとlintを実行するには、初期設定に加えてuv、Node.js、npm、hadolintを用意します。
uvとPythonのバージョンは[pyproject.toml](pyproject.toml)、Node.jsとnpmのバージョンは[package.json](package.json)で確認できます。

```sh
uv python install
uv sync --dev
uv tool run pre-commit install
npm ci
uv run python -m unittest
npm run lint
```

Pythonの整形には`uv tool run black .`を使います。
コマンドの追加時は[振り分け処理](plugins/hato.py)と、`help`が読む[commands.txt](commands.txt)を更新します。
この文書は[README.template.md](README.template.md)とコマンド一覧から[CIで生成](.github/workflows/update-readme-hato-bot.yml)します。

共通のCI設定は[自動でsudden-deathに配布](.github/workflows/pr-copy-ci-hato-bot.yml)します。
逆に、[整形処理](scripts/pr_format/pr_format/format.sh)はsudden-deathの`master`を参照して`uv.lock`を更新します。
整形の差分が繰り返し出る場合は、ログの`Updated sudden-death`とロックファイルのコミットを比較してください。

## 鳩botコマンド一覧

- 角かっこ内は実際の引数に置き換えます。

  ```text
  amesh ... 東京のamesh(雨雲情報)を表示する。
    amesh [text] ... 指定した地名・住所・郵便番号[text]のamesh(雨雲情報)を表示する。
    amesh [緯度 (float)] [経度 (float)] ... 指定した座標([緯度 (float)], [経度 (float)])のamesh(雨雲情報)を表示する。
    amedas ... 東京のamedas(気象情報)を表示する。
    amedas [text] ... 指定した地名・住所・郵便番号[text]のamedas(気象情報)を表示する。
    amedas [緯度 (float)] [経度 (float)] ... 指定した座標([緯度 (float)], [経度 (float)])のamedas(気象情報)を表示する。
    電力 ... 東京電力管内の電力使用率を表示する。
    標高 ... 東京の標高を表示する。
    標高 [text] ... 指定した地名・住所・郵便番号[text]の標高を表示する。
    標高 [緯度 (float)] [経度 (float)] ... 指定した座標([緯度 (float)], [経度 (float)])の標高を表示する。
    eq ... 最新の地震情報を3件表示する。
    textlint [text] ... 文字列[text]を校正する。
    text list ... パワーワード一覧を表示する。
    text random ... パワーワードをひとつ、ランダムで表示する。
    text show [int] ... 指定した番号[int]のパワーワードを表示する。
    text add [text] ... パワーワードに[text]を登録する。
    text delete [int] ... 指定した番号[int]のパワーワードを削除する。
    >< [text] ... 文字列[text]を吹き出しで表示する。
    にゃーん ... 「よしよし」と返す。
    おみくじ ... おみくじを引いて返す。
    version ... バージョン情報を表示する。
    chat [text] ... ChatGPTで文章生成する。
    画像生成 [text] ... openAIのImage generationで画像生成する。[text]は英語での入力推奨。
    ping ... 「ping」したら「PONG」と返す。
  ```

## 関連情報

- [変更履歴](CHANGELOG.md)
- [バグ報告・機能の要望](https://github.com/dev-hato/hato-bot/issues)
- [Web Services by Yahoo! JAPAN](https://developer.yahoo.co.jp/sitemap/)
