"""Button platform for SoundTouch Reborn."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
    """Set up ST Reborn buttons."""
    coordinator: StRebornCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            StRebornIdentifyButton(coordinator, entry),
            StRebornRestartButton(coordinator, entry),
        ]
    )


class _StRebornBaseButton(CoordinatorEntity[StRebornCoordinator], ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: StRebornCoordinator, entry: ConfigEntry, key: str) -> None:
        super().__init__(coordinator)
        version = coordinator.data.get("version", {})
        info = coordinator.data.get("settings", {}).get("info", {})
        device_id = version.get("boxDeviceID") or info.get("deviceID") or entry.entry_id
        self._attr_unique_id = f"{device_id}_{key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, device_id)})


class StRebornIdentifyButton(_StRebornBaseButton):
    """Identify the speaker."""

    _attr_name = "Identify"
    _attr_icon = "mdi:bullhorn"

    def __init__(self, coordinator: StRebornCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "identify")

    async def async_press(self) -> None:
        await self.coordinator.client.identify()


class StRebornRestartButton(_StRebornBaseButton):
    """Restart the ST Reborn agent on the speaker."""

    _attr_name = "Restart Agent"
    _attr_icon = "mdi:restart"

    def __init__(self, coordinator: StRebornCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "restart")

    async def async_press(self) -> None:
        await self.coordinator.client.restart()
