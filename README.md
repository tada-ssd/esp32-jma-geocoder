# esp32-jma-geocoder

ESP32-S3 で動作する、気象庁の警報区分（市町村級）の逆ジオコーダーです。緯度経度を与えると、地震・気象・洪水・火山の 4 カテゴリの地域コードと名称を返します。データパック（GEO1 形式）とデコーダ本体は姉妹リポジトリ jma-geocoder-lite にあり、本リポジトリはその ESP32 への実装です。

*Reverse geocoder for JMA warning areas (municipality level) on ESP32-S3. The data pack and the portable decoder live in the sister repository jma-geocoder-lite.*

## Getting Started（導入）

開発とテストの目的で、ローカルマシン上でプロジェクトのコピーを作成して実行する手順を示します。

### Prerequisites（前提条件）

- フラッシュ 8 MB の ESP32-S3 ボード（動作確認は M5Stack StampS3）
- arduino-cli（esp32 core 4.0.0）または Arduino IDE
- Python 3（セットアップスクリプトの実行に使用）

### Installing（インストール）

1. データパックを取得し、両スケッチへ `geo_data.h` を生成します。姉妹リポジトリが隣にチェックアウトされていればそこから、無ければ GitHub から取得します。

```
python3 setup_pack.py
```

2. ファームウェアをビルドします。

```
arduino-cli compile --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc geo-api-esp
```

3. ボードへ書き込みます。

```
arduino-cli upload --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc -p <PORT> geo-api-esp
```

4. 初回起動時は設定用 AP `GEO-LOOKUP-SETUP` が立ちます。接続して http://192.168.4.1/ で SSID とパスワードを入力すると再起動して接続し、シリアルに `STA: http://<IP>/` と表示されます。その URL（または mDNS 名 `geolookup.local`）を開くと地図ページが表示され、クリックした地点の 4 カテゴリのコードと名称が表示されます。

シリアル版（`geo-serial-esp/`）も同じ手順でビルド・書き込みできます。各スケッチの詳細はフォルダ内の README を参照してください。

## Running the tests（テストの実行）

### Break down into end to end tests（テストの詳細説明）

- GitHub Actions（`.github/workflows/ci.yml`）が push のたびに、姉妹リポジトリのパックを使って両スケッチのコンパイルを実行します
- 実機ベンチ：StampS3 での検索性能は平均 244 ms（warm 平均 131 ms）、最大 1.71 s です。測定方法と結果は `BENCH.md` を参照してください
- シリアル版の疎通確認：書き込み後にシリアル（115200 baud）へ `PING` を送ると `{"ok":true}` が返ります。`35.681 139.767` を送ると東京駅付近のコードが JSON で返ります

### And coding style tests（コーディングスタイルのテスト）

リンタの強制はありません。Python スクリプトは標準ライブラリのみで記述されています。

## Deployment（デプロイ方法）

- パーティションは各スケッチ同梱の `partitions.csv`（app 0x7A0000 + coredump）を使用します
- WiFi 版の設定を消去する場合は `/wifireset` を開いて再起動してください
- シリアル版を PC の地図ページから使う場合は `geo-serial-pc/` のプロキシを起動します（PC 側では計算しません）

## Built With（ビルド方法）

- Arduino core for ESP32 4.0.0（Espressif）
- jma-geocoder-lite のデコーダ（`geo_impl.h`、`names4.h`。取り込み元は `decoder-source.txt` に記録し、`sync_decoder.py` で同期します）
- Leaflet 1.9.4（地図ページ）

## Contributing（コントリビュート）

プルリクエストのプロセスについては `CONTRIBUTING.md` を参照してください。

## Versioning（バージョン管理）

バージョン管理には SemVer を使用します。利用可能なバージョンについては、このリポジトリのタグを参照してください。使用しているデータパックの版は姉妹リポジトリの `data/PROVENANCE.json` に記録されます。

## Authors（著者）

- **tada-ssd** - *初期作業*

## License（ライセンス）

コードは MIT ライセンスの下でライセンスされています。詳細は `LICENSE` ファイルを参照してください。

データパックは気象庁の利用条件（政府標準利用規約 第 2.0 版）に従います。詳細は `NOTICE.md` を参照してください。

## Acknowledgments（謝辞）

- 気象庁 - 防災情報 GIS データの公開
- 国土地理院 - 地理院タイル
- jma-geocoder-lite プロジェクト（データパックとデコーダ）
- Leaflet / miniz の各プロジェクト
