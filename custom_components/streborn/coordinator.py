"""DataUpdateCoordinator for SoundTouch Reborn."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import StRebornClient, StRebornConnectionError
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class StRebornCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator that polls ST Reborn local endpoints."""

    def __init__(self, hass: HomeAssistant, client: StRebornClient, name: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{name}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            version = await self.client.get_version()
            settings = await self.client.get_settings()
            now_playing = await self.client.get_now_playing()
        except StRebornConnectionError as err:
            raise UpdateFailed(f"Unable to reach ST Reborn: {err}") from err

        return {
            "version": version,
            "settings": settings,
            "now_playing": now_playing,
        }
