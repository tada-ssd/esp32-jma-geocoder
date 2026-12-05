[English](README.en.md) | 日本語

# esp32-jma-geocoder

ESP32-S3 で動作する、気象庁の警報区分（市町村級）の逆ジオコーダーです。データパックとデコーダは姉妹リポジトリ [jma-geocoder-lite](https://github.com/tada-ssd/jma-geocoder-lite) のもので、本リポジトリはその ESP32 実装です。緯度経度から地震・気象・洪水・火山の 4 カテゴリのコードと名称を返します。

|  | geo-api-esp（WiFi 版） | geo-serial-esp（シリアル版） |
|---|---|---|
| 接続 | WiFi | USB CDC シリアル（115200 baud） |
| 入力 | ブラウザの地図／HTTP API | `lat lon` のテキスト行 |
| 出力 | 地図表示／JSON | JSON 1 行 |
| PC 側 | 表示のみ（計算は ESP） | プロキシが地図を配信し問い合わせを中継 |

動作環境：フラッシュ 8 MB の ESP32-S3（確認機材は M5Stack StampS3）、esp32 core 4.0.0。

## クイックスタート

```sh
python3 setup_pack.py   # 姉妹リポジトリからパックを取得し、両スケッチへ geo_data.h を生成
arduino-cli compile --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc geo-api-esp
arduino-cli upload  --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc -p <PORT> geo-api-esp
```

WiFi 版の初回起動時は設定用 AP `GEO-LOOKUP-SETUP` が立ちます。接続して http://192.168.4.1/ で SSID とパスワードを入力すると再起動して接続し、シリアルに `STA: http://<IP>/` と表示されます。その URL（または mDNS 名 `geolookup.local`）で地図ページが開きます。設定の消去は `/wifireset` です。各スケッチの詳細はフォルダ内の README を参照してください。

## 使い方

### HTTP API（WiFi 版）

```
GET /lookup?lat=35.6586&lon=139.7454
```
```json
{"lat":35.65860,"lon":139.74540,"us":1234,
 "quake":{"code":"1310300","name":"港区","region":"東京都港区"},
 "weather":{"code":"1310300","name":"港区","region":"東京都港区"},
 "river":{"code":"1310300","name":"港区","region":"東京都港区"},
 "volcano":{"code":"1310300","name":"港区","region":"東京都港区"}}
```

`us` は ESP 側の実測応答時間（マイクロ秒）。海上・範囲外では各カテゴリが `null` になります。

### シリアル版

1 行送ると JSON 1 行が返ります。

```
PING            -> {"ok":true}
35.6586 139.7454 -> {"lat":35.65860,"lon":139.74540,"us":...,"quake":{"code":"1310300","name":"港区","region":"東京都港区"},...}
```

PC の地図ページから使う場合は `geo-serial-pc/` のプロキシを起動してください（PC 側では計算しません）。

## 性能

StampS3 実機：検索の平均 244 ms（warm 平均 131 ms）、最大 1.71 s。測定方法と内訳は [BENCH.md](BENCH.md)。

## 実装メモ

- 計算は専用タスクで実行します（Web ハンドラ内では inflate の作業領域がスタックに収まりません）。WiFi 版の計算タスク（48 KB）は WiFi 接続後に生成します
- デコーダの作業バッファは静的確保です。WiFi 併用時に実行時 malloc が失敗すると「全て該当なし」になるためです
- スケッチ内のデコーダ一式（`geo_impl.h` 等）は姉妹リポジトリからのコピーで、取り込み元は `decoder-source.txt` に記録しています。同期は `sync_decoder.py` で行います

## ライセンス

コードは MIT ライセンス（`LICENSE`）。データパックは公共データ利用規約（第 1.0 版）（PDL1.0）に従います。出典は気象庁ホームページ（https://www.data.jma.go.jp/developer/gis.html ）で、パックは同データを加工して作成したものです。詳細は [NOTICE.md](NOTICE.md)、コントリビュートは [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。
