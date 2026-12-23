# SoundTouch Reborn (ST Reborn) for Home Assistant

Local Home Assistant integration for Bose SoundTouch speakers running [ST Reborn](https://github.com/JRpersonal/streborn) (`http://<speaker-ip>:8888`).

## Features
- **100% Local Polling** via ST Reborn's REST API (port `8888`)
- **Media Player** entity with power, volume, mute, play/pause/stop, next/previous track, now-playing metadata, and individual source selection (`AUX IN 1`, `AUX IN 2`, `AUX IN 3`, `Bluetooth`, etc.)
- **Bass** control (`number` entity, `-9` to `0`)
- **Identify** and **Restart** buttons (`button` entities)

## Installation via Home Assistant Marketplace / HACS
1. Push this repository to GitHub.
2. In Home Assistant, go to **Settings → Marketplace** (or **HACS**) → **Add from link** (Custom repositories).
3. Paste your GitHub repository URL and select **Integration**.
4. Install **SoundTouch Reborn (ST Reborn)** and restart Home Assistant.
5. Go to **Settings → Devices & Services → Add Integration → SoundTouch Reborn**, then enter your speaker's IP address (e.g., `10.38.2.201`) and port (`8888`).
