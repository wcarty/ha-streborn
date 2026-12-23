"""Media player platform for SoundTouch Reborn."""

from __future__ import annotations

from typing import Any

from homeassistant.components.media_player import (
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import StRebornCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ST Reborn media player."""
    coordinator: StRebornCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([StRebornMediaPlayer(coordinator, entry)])


class StRebornMediaPlayer(CoordinatorEntity[StRebornCoordinator], MediaPlayerEntity):
    """Representation of a Bose SoundTouch speaker managed by ST Reborn."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_device_class = MediaPlayerDeviceClass.SPEAKER
    _attr_supported_features = (
        MediaPlayerEntityFeature.TURN_ON
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.VOLUME_SET
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.SELECT_SOURCE
        | MediaPlayerEntityFeature.PLAY
        | MediaPlayerEntityFeature.PAUSE
        | MediaPlayerEntityFeature.STOP
        | MediaPlayerEntityFeature.NEXT_TRACK
        | MediaPlayerEntityFeature.PREVIOUS_TRACK
    )

    def __init__(self, coordinator: StRebornCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        version = coordinator.data.get("version", {})
        info = coordinator.data.get("settings", {}).get("info", {})
        device_id = version.get("boxDeviceID") or info.get("deviceID") or entry.entry_id
        self._attr_unique_id = f"{device_id}_media_player"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=version.get("friendlyName") or entry.title,
            manufacturer="Bose (ST Reborn)",
            model=version.get("model") or info.get("type") or "SoundTouch",
            sw_version=version.get("version"),
        )

    def _source_map(self) -> dict[str, tuple[str, str]]:
        """Map display names to (source, sourceAccount) tuples."""
        mapping: dict[str, tuple[str, str]] = {}
        sources = self.coordinator.data.get("settings", {}).get("sources", [])
        for item in sources:
            src = item.get("source", "")
            acct = item.get("sourceAccount", "")
            if src in ("AUX", "BLUETOOTH"):
                label = item.get("displayName") or (f"{src} {acct}".strip() if acct else src.title())
                mapping[label] = (src, acct)
        return mapping

    @property
    def state(self) -> MediaPlayerState:
        np = self.coordinator.data.get("now_playing", {})
        src = (np.get("source") or "").upper()
        play_status = (np.get("play_status") or "").upper()

        if src == "STANDBY":
            return MediaPlayerState.OFF
        if play_status == "PLAY_STATE":
            return MediaPlayerState.PLAYING
        if play_status == "PAUSE_STATE":
            return MediaPlayerState.PAUSED
        if play_status == "BUFFERING_STATE":
            return MediaPlayerState.BUFFERING
        if src in ("", "INVALID_SOURCE"):
            return MediaPlayerState.IDLE
        return MediaPlayerState.ON

    @property
    def volume_level(self) -> float | None:
        vol = self.coordinator.data.get("settings", {}).get("volume", {}).get("actual")
        if vol is None:
            return None
        return max(0.0, min(1.0, float(vol) / 100.0))

    @property
    def is_volume_muted(self) -> bool | None:
        return self.coordinator.data.get("settings", {}).get("volume", {}).get("muted")

    @property
    def source(self) -> str | None:
        np = self.coordinator.data.get("now_playing", {})
        src = np.get("source") or ""
        acct = np.get("source_account") or ""
        if src in ("", "STANDBY", "INVALID_SOURCE"):
            return None
        for label, (s, a) in self._source_map().items():
            if s == src and a == acct:
                return label
        return src

    @property
    def source_list(self) -> list[str]:
        return list(self._source_map().keys())

    @property
    def media_title(self) -> str | None:
        np = self.coordinator.data.get("now_playing", {})
        return np.get("track") or np.get("station_name")

    @property
    def media_artist(self) -> str | None:
        return self.coordinator.data.get("now_playing", {}).get("artist")

    @property
    def media_album_name(self) -> str | None:
        return self.coordinator.data.get("now_playing", {}).get("album")

    @property
    def media_image_url(self) -> str | None:
        return self.coordinator.data.get("now_playing", {}).get("art")

    async def async_turn_on(self) -> None:
        await self.coordinator.client.set_power(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        await self.coordinator.client.set_power(False)
        await self.coordinator.async_request_refresh()

    async def async_set_volume_level(self, volume: float) -> None:
        await self.coordinator.client.set_volume(round(volume * 100))
        await self.coordinator.async_request_refresh()

    async def async_mute_volume(self, mute: bool) -> None:
        await self.coordinator.client.set_mute(mute)
        await self.coordinator.async_request_refresh()

    async def async_select_source(self, source: str) -> None:
        mapping = self._source_map()
        if source in mapping:
            src, acct = mapping[source]
            await self.coordinator.client.set_source(src, acct)
        else:
            await self.coordinator.client.set_source(source, "")
        await self.coordinator.async_request_refresh()

    async def async_media_play(self) -> None:
        await self.coordinator.client.play_pause(pause=False)
        await self.coordinator.async_request_refresh()

    async def async_media_pause(self) -> None:
        await self.coordinator.client.play_pause(pause=True)
        await self.coordinator.async_request_refresh()

    async def async_media_stop(self) -> None:
        await self.coordinator.client.stop()
        await self.coordinator.async_request_refresh()

    async def async_media_next_track(self) -> None:
        await self.coordinator.client.next_track()
        await self.coordinator.async_request_refresh()

    async def async_media_previous_track(self) -> None:
        await self.coordinator.client.prev_track()
        await self.coordinator.async_request_refresh()
