# 鳩bot

![pr-test](https://github.com/dev-hato/hato-bot/workflows/pr-test/badge.svg)

Slack、Discord、Misskey向けのボットです。
`amesh 東京`で雨雲の画像、`eq`で最新の地震情報、`help`でコマンド一覧を確認できます。
現在の`develop`ではSlackの[メンションへの返信](doc/02_Setting_to_Event_URL.md)ができないため、HTTP経由でコマンドを実行してください。

![鳩botへのメンションと応答例](doc/img/hato-bot-run-1.png)

## 初期設定

Docker Composeが使える環境でリポジトリを取得します。起動・開発の例は開発版の`develop`を対象としています。
安定版を取得する場合は、最初の行を`git clone -b master https://github.com/dev-hato/hato-bot.git`に置き換えてください。
uvを使う手順は`develop`で実行してください。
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

地名・住所・郵便番号の検索には[Yahoo! JAPANのClient ID](doc/05_Get_Yahoo_API_Token.md)を用意します。
`標高`は緯度と経度を直接指定してもClient IDが必要です。

`chat`と`画像生成`には[OpenAIのAPIキー](doc/06_Get_OpenAI_API_Token.md)を設定します。
登録済みのコマンドに一致しない入力も`chat`として処理し、OpenAIに送信します。
入力ミスでも課金される場合があるため、利用者に送信先と料金を知らせてください。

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

DiscordとMisskeyでは、ボットへのメンションの後に半角スペースを入れて`ping`と送り、`PONG`と返ることを確認します。

コードや`.env`の変更を反映するには、もう一度`docker compose up --build -d --wait`を実行します。
停止するには同じ`TAG_NAME`を設定した状態で`docker compose down`を実行します。

### Slackモードの動作を確認する

[イベントの受信先](doc/02_Setting_to_Event_URL.md)を登録すると、Slackから`/slack/events`にメンションが届きます。
現在の`develop`では[新規メンションの処理](run.py)が返信前に止まるため、コマンドの動作はHTTP経由で確認します。

次の2つのHTTP経路はイベントの受信先を登録せずに使えます。
`/healthcheck`では、応答に`PONG`が含まれることを確認します。Slackには投稿しません。
この経路では入力をHTMLエスケープしてからコマンドを判定するため、`>< hello`も[`chat`として処理](doc/06_Get_OpenAI_API_Token.md)し、OpenAIに送信します。

```sh
curl -H 'Content-Type: application/json' -d '{"message":"ping"}' http://localhost:3000/healthcheck
```

Slackに投稿する場合は、起動中のコンテナで[投稿スクリプト](post_command.py)を実行します。
スクリプトは`/`にリクエストを送り、ボットがチャンネルにコマンドと応答を投稿します。
ボットを招待したチャンネルのIDと自分のユーザーIDを指定してください。

```sh
TAG_NAME=local docker compose exec hato-bot uv run post_command.py --channel C0123A4B5C6 --user U012A34BCDE ping
```

## SlackモードをFly.ioに初めてデプロイする

[テンプレート](fly.template.toml)はHTTPリクエストに応じて[マシンを自動停止・起動](https://docs.fly.io/launch/autostop-autostart)する設定です。
DiscordとMisskeyではボットから接続するため、停止中のマシンはメンションを受けても起動しません。
これらのモードでは、ボットを常時起動できる環境を用意してください。

[Fly.io](https://fly.io/dashboard/)でアカウントと課金設定を確認し、`fly`コマンドでログインします。
Docker Composeと[yq](https://github.com/mikefarah/yq)も必要です。

1. [fly.template.toml](fly.template.toml)を`fly.toml`にコピーし、アプリ名とリージョンを設定します。
2. `.env`を確認します。[デプロイスクリプト](flyio_deploy.sh)は`DATABASE_URL`を除く値をシークレットに登録し、アプリとPostgreSQLを新規作成します。料金を事前に確認してください。
3. Slackのイベント受信に必要なのは`/slack/events`です。テンプレートでは経路を制限していないため、デプロイ前に[ローカル確認用の経路](run.py)の`/`と`/healthcheck`を外部から呼び出せないようにします。
4. スクリプトは[`docker compose images`](https://docs.docker.com/reference/cli/docker/compose/images/)で作成済みのコンテナからイメージIDを取得します。リポジトリのルートで、ブランチ名をタグにしてコンテナを作成してからデプロイします。

   ```sh
   export TAG_NAME=develop
   docker compose create --build hato-bot
   ./flyio_deploy.sh
   ```

## 開発と検証

`develop`でコード変更を監視するには、通常の起動コマンドの代わりに次を使います。

```sh
TAG_NAME=local docker compose -f docker-compose.yml -f dev.base.docker-compose.yml -f dev.docker-compose.yml up --build --watch
```

ローカルでテストとlintを実行するには、初期設定に加えて次の環境を用意します。

- uvとPythonのバージョンは[pyproject.toml](pyproject.toml)に合わせます。
- Python 3.14では[uv.lock](uv.lock)のNumPy 2.2.6をソースからビルドするため、CとC++のコンパイラが必要です。Debianでは[Dockerfile](Dockerfile)と同様に`build-essential`とOpenCV用のライブラリをインストールします。
- Node.jsはDockerfileと同じ24系なら`24.15.0`以上を使います。[.npmrc](.npmrc)で`engine-strict=true`を指定しているため、[package-lock.json](package-lock.json)の`ini`が要求するバージョンも満たす必要があります。
- npmは[package.json](package.json)の`packageManager`に合わせます。
- Dockerfileの検査にはhadolintを使います。

```sh
uv python install
uv sync --dev
uv run pre-commit install
npm ci
uv run python -m unittest
uv run pylint --rcfile .python-lint *.py
npm run lint:markdown
npm run lint:text
```

Pylintはプロジェクトの依存を読み込むため、`uv run`で実行します。Pythonの整形には`uv run black .`を使います。
SQL、型、Dockerfile、シークレットの検査コマンドは[package.json](package.json)の`scripts`を参照してください。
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
