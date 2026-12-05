# esp32-jma-geocoder

ESP32-S3 で動く、気象庁の警報区分（市町村級）逆ジオコーダーです。緯度経度を与えると、地震・気象・洪水・火山の4カテゴリの地域コードと名称を返します。

データパックとデコーダ本体は姉妹リポジトリ **[jma-geocoder-lite](https://github.com/tada-ssd/jma-geocoder-lite)** にあります（GEO1 形式、3.7 MB のパック、全国検証で陸点の 98.91% が元データと完全一致・誤差は全て境界から 250 m 以内）。本リポジトリはその ESP32 への実装です。

*Reverse geocoder for JMA warning areas (municipality level) on ESP32-S3. The data pack and the portable decoder live in the sister repository [jma-geocoder-lite](https://github.com/tada-ssd/jma-geocoder-lite).*

## ファームウェア2種

| スケッチ | 概要 |
|---|---|
| `geo-api-esp/` | WiFi 版。ESP が地図ページと `/lookup` API を自前配信し、計算も ESP で完結（初回は設定用 AP ポータル、mDNS `geolookup.local` 対応） |
| `geo-serial-esp/` | USB シリアル版。`lat lon` を送ると JSON で返す。PC 側の地図ページは `geo-serial-pc/` のプロキシが配信し、問い合わせを中継（PC は計算しない） |

## セットアップとビルド

前提：フラッシュ 8 MB の ESP32-S3（StampS3 等）、arduino-cli（esp32 core 4.0.0）または Arduino IDE。

```sh
python3 setup_pack.py     # 姉妹リポジトリからパックを取得し、両スケッチへ geo_data.h を生成
arduino-cli compile --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc geo-api-esp
arduino-cli upload  --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc -p <PORT> geo-api-esp
```

パーティションは各スケッチ同梱の `partitions.csv`（app 0x7A0000＋coredump）を使います。各スケッチの詳細はフォルダ内の README を参照してください。

## 実機性能

StampS3（ESP32-S3）実測：検索の平均 244 ms（warm 平均 131 ms）、最大 1.71 s。詳細は `BENCH.md`。

## 実装メモ

- 逆ジオコーダの計算は専用タスクで実行します（Web ハンドラ内では inflate の作業領域がスタックに収まらないため）。WiFi 版は計算タスクを WiFi 接続後に生成し、デコーダの作業バッファは静的確保にしています（経緯は各スケッチの README とコード内コメント）
- スケッチ内の `geo_impl.h`、`names4.h`、`impl.h`、`test_points.h` は jma-geocoder-lite からのコピーです（取り込み元は `decoder-source.txt` に記録）。デコーダの更新は姉妹リポジトリ側で行い、`sync_decoder.py` でこちらへ取り込みます

## データの出所と条件

パックは気象庁「気象データ高度利用ポータル」の GIS シェープファイルを加工したものです（出典：気象庁）。利用条件（政府標準利用規約 第2.0版、出典と加工の明記）は姉妹リポジトリの NOTICE を参照してください。地図ページのタイルは地理院タイル（国土地理院）を使用しています。

## ライセンス

コードは MIT ライセンス（`LICENSE`）。データは気象庁の利用条件に従います。
