English | [日本語](README.md)

# esp32-jma-geocoder

A reverse geocoder for Japan Meteorological Agency (JMA) warning areas (municipality level) running on ESP32-S3. The data pack and decoder are from the sister repository [jma-geocoder-lite](https://github.com/tada-ssd/jma-geocoder-lite); this repository is the ESP32 implementation. Given a latitude and longitude, it returns the area codes and names for four categories: earthquake, weather, river flood, and volcano.

|  | geo-api-esp (WiFi) | geo-serial-esp (serial) |
|---|---|---|
| Connection | WiFi | USB CDC serial (115200 baud) |
| Input | Browser map / HTTP API | a `lat lon` text line |
| Output | Map display / JSON | one JSON line |
| PC side | Display only (computation on the ESP) | A proxy serves the map page and relays queries |

Requirements: an ESP32-S3 with 8 MB flash (verified on an M5Stack StampS3), esp32 core 4.0.0.

## Quick start

```sh
python3 setup_pack.py   # fetch the pack from the sister repo, generate geo_data.h into both sketches
arduino-cli compile --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc geo-api-esp
arduino-cli upload  --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc -p <PORT> geo-api-esp
```

On first boot, the WiFi variant starts a configuration access point `GEO-LOOKUP-SETUP`. Connect to it, open http://192.168.4.1/, and enter your SSID and password; the device reboots, connects, and prints `STA: http://<IP>/` on the serial console. That URL (or the mDNS name `geolookup.local`) opens the map page. To erase the configuration, open `/wifireset`. See the README in each sketch folder for details.

## Usage

### HTTP API (WiFi variant)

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

`us` is the response time measured on the ESP, in microseconds. Over the sea or outside coverage, each category is `null`. Place names are in Japanese, as stored in the data.

### Serial variant

Send one line, receive one JSON line.

```
PING            -> {"ok":true}
35.6586 139.7454 -> {"lat":35.65860,"lon":139.74540,"us":...,"quake":{"code":"1310300","name":"港区","region":"東京都港区"},...}
```

To use it from a PC map page, run the proxy in `geo-serial-pc/` (the PC performs no computation).

## Performance

On a StampS3: 244 ms average per lookup (131 ms warm), 1.71 s maximum. See [BENCH.md](BENCH.md) for the method and breakdown.

## Implementation notes

- Lookups run in a dedicated task (the inflate workspace does not fit in the web handler's stack). In the WiFi variant, the lookup task (48 KB stack) is created after WiFi connects.
- The decoder's work buffers are statically allocated: with WiFi active, a runtime malloc failure would otherwise turn into "no match" for every query.
- The decoder files in the sketches (`geo_impl.h`, etc.) are copies from the sister repository; the source commit is recorded in `decoder-source.txt`, and `sync_decoder.py` keeps them in sync.

## License

The code is MIT licensed (`LICENSE`). The data pack is provided under the Public Data License v1.0 (PDL1.0). Source: Japan Meteorological Agency website (https://www.data.jma.go.jp/developer/gis.html); the pack was created by processing that data. See [NOTICE.md](NOTICE.md) for details and [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute (in Japanese).
