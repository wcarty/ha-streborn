<p align="center">
  <img src="custom_components/streborn/brand/logo.png" alt="SoundTouch Reborn" width="380" />
</p>

<p align="center">
  <a href="https://github.com/wcarty/ha-streborn/releases"><img src="https://img.shields.io/github/v/release/wcarty/ha-streborn?style=for-the-badge" alt="GitHub Release" /></a>
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=wcarty&repository=ha-streborn&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open a repository inside the Home Assistant Community Store." /></a>
</p>

# SoundTouch Reborn (ST Reborn) for Home Assistant

Local Home Assistant integration for Bose SoundTouch speakers running [ST Reborn](https://github.com/JRpersonal/streborn) (`http://<speaker-ip>:8888`).

## Features
- **100% Local Polling** via ST Reborn's REST API (port `8888`) — no cloud required
- **Media Player** entity with power, volume, mute, play/pause/stop, next/previous track, now-playing metadata, individual source selection (`AUX IN 1`, `AUX IN 2`, `AUX IN 3`, `Bluetooth`), and clean `idle`/`off` states
- **Bass** slider (`number` entity, `-9` to `0`)
- **Identify** and **Restart Agent** buttons (`button` entities)

## Installation

### Option 1: One-Click Install (Home Assistant Marketplace / HACS)
Click the badge below to open this repository directly in Home Assistant:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=wcarty&repository=ha-streborn&category=integration)

Or add it manually:
1. Go to **Settings → Marketplace** (or **HACS**) → **Add from link** (Custom repositories).
2. Paste `https://github.com/wcarty/ha-streborn` and select **Integration**.
3. Install **SoundTouch Reborn (ST Reborn)** and restart Home Assistant.

### Option 2: Setup in Home Assistant
1. Click the badge below (or go to **Settings → Devices & Services → Add Integration → SoundTouch Reborn**):

   [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=streborn)

2. Enter your speaker's IP address (e.g. `10.38.2.201`) and port (`8888`).
