# 出典・ライセンスに関する注記

## 気象庁データ

本リポジトリのファームウェアが使うデータパック（GEO1 形式）は、姉妹リポジトリ jma-geocoder-lite で配布されているもので、気象庁が「気象データ高度利用ポータル」で公開する GIS シェープファイルを加工して作成したものです。

- 出典：気象庁（Japan Meteorological Agency）
- 本データは、元のシェープファイルを簡略化・再符号化する加工を行っています
- 利用条件：政府標準利用規約（第2.0版）に準拠。出典の記載と、加工した旨の明記が必要です。詳細は jma-geocoder-lite の NOTICE.md と気象庁の利用規約（https://www.jma.go.jp/jma/kishou/info/coment.html ）を確認してください

## 地理院タイル

地図ページ（`geo-api-esp` のページテンプレート、`geo-serial-pc`）は国土地理院の「地理院タイル」を表示に使用します。出典：地理院タイル（国土地理院）。

## 第三者ソフトウェア

- **Leaflet 1.9.4**（生成済みページヘッダ内）: BSD 2-Clause License。ライセンス文はファイル内の表記を参照
- **miniz / tinfl**: パブリックドメイン。ESP32 では ROM 内蔵の tinfl を使用
- **ESP32 Arduino core**: 上流（Espressif / Arduino）のライセンスに従います

## 本リポジトリのコード

MIT ライセンス（`LICENSE` 参照）。データおよび第三者ソフトウェアには適用されません。
