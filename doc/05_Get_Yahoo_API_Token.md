# Yahoo! JAPANのClient IDを取得する

`amesh`、`amedas`、`標高`は、地名・住所・郵便番号から[座標を検索](../library/geo.py)するときにClient IDを使います。
場所を省略すると「東京」を検索します。Yahoo! JAPANで座標が見つからない場合は国土地理院でも検索します。
[標高の取得](../plugins/hato.py)にはYahoo! JAPANの標高APIを使うため、緯度と経度を直接指定してもClient IDが必要です。

1. Yahoo! JAPAN IDでログインし、[アプリケーション登録画面](https://e.developer.yahoo.co.jp/register)を開きます。
2. [ご利用ガイド](https://developer.yahoo.co.jp/start/)に沿ってアプリケーションを登録します。
3. 発行されたClient IDを`.env`の`YAHOO_API_TOKEN`に設定します。

[起動手順に戻る](../README.md)
