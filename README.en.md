English | [日本語](README.md)

# esp32-jma-geocoder

A reverse geocoder for Japan Meteorological Agency (JMA) warning areas (municipality level) running on ESP32-S3. Given a latitude and longitude, it returns the area codes and names for four categories: earthquake, weather, river flood, and volcano. The data pack (GEO1 format) and the decoder itself live in the sister repository jma-geocoder-lite; this repository is the ESP32 implementation.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

- An ESP32-S3 board with 8 MB flash (verified on an M5Stack StampS3)
- arduino-cli (esp32 core 4.0.0) or the Arduino IDE
- Python 3 (to run the setup script)

### Installing

1. Fetch the data pack and generate `geo_data.h` into both sketches. If the sister repository is checked out next to this one it is used; otherwise the pack is downloaded from GitHub.

```
python3 setup_pack.py
```

2. Build the firmware.

```
arduino-cli compile --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc geo-api-esp
```

3. Upload it to the board.

```
arduino-cli upload --fqbn esp32:esp32:esp32s3:FlashSize=8M,PartitionScheme=custom,CDCOnBoot=cdc -p <PORT> geo-api-esp
```

4. On first boot, the configuration access point `GEO-LOOKUP-SETUP` starts. Connect to it, open http://192.168.4.1/, and enter your WiFi SSID and password; the device reboots, connects, and prints `STA: http://<IP>/` on the serial console. Open that URL (or the mDNS name `geolookup.local`) to see the map page; clicking a point shows the four category codes and names for that location.

The serial variant (`geo-serial-esp/`) builds and uploads the same way. See the README in each sketch folder for details.

## Running the tests

### Break down into end to end tests

- GitHub Actions (`.github/workflows/ci.yml`) compiles both sketches on every push, using the data pack from the sister repository.
- On-device benchmark: on a StampS3, lookups average 244 ms (131 ms warm) with a maximum of 1.71 s. See `BENCH.md` for the method and results.
- Serial variant smoke test: after flashing, send `PING` over serial (115200 baud) and it replies `{"ok":true}`. Sending `35.681 139.767` returns the codes near Tokyo Station as JSON.

### And coding style tests

No linter is enforced. The Python scripts use the standard library only.

## Deployment

- Partitions come from the `partitions.csv` bundled with each sketch (app 0x7A0000 + coredump).
- To erase the WiFi configuration of the WiFi variant, open `/wifireset` and reboot.
- To use the serial variant from a PC map page, run the proxy in `geo-serial-pc/` (the PC performs no computation).

## Built With

- Arduino core for ESP32 4.0.0 (Espressif)
- The jma-geocoder-lite decoder (`geo_impl.h`, `names4.h`; the source commit is recorded in `decoder-source.txt` and synced with `sync_decoder.py`)
- Leaflet 1.9.4 (map pages)

## Contributing

Please see `CONTRIBUTING.md` for the pull request process (in Japanese).

## Versioning

We use SemVer for versioning. For the versions available, see the tags on this repository. The version of the data pack in use is recorded in the sister repository's `data/PROVENANCE.json`.

## Authors

- **tada-ssd** - *Initial work*

## License

The code is licensed under the MIT License - see the `LICENSE` file for details.

The data pack is provided under the Japan Meteorological Agency's terms of use (Government Standard Terms of Use v2.0) - see `NOTICE.md` for details.

## Acknowledgments

- Japan Meteorological Agency - for publishing the disaster-prevention GIS data
- Geospatial Information Authority of Japan - GSI Tiles
- The jma-geocoder-lite project (data pack and decoder)
- The Leaflet and miniz projects
