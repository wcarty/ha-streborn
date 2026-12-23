"""Number platform for SoundTouch Reborn (Bass control)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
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
    """Set up ST Reborn number entities."""
    coordinator: StRebornCoordinator = hass.data[DOMAIN][entry.entry_id]
    bass = coordinator.data.get("settings", {}).get("bass", {})
    if bass.get("available", True):
        async_add_entities([StRebornBassNumber(coordinator, entry)])


class StRebornBassNumber(CoordinatorEntity[StRebornCoordinator], NumberEntity):
    """Bass level control for SoundTouch Reborn."""

    _attr_has_entity_name = True
    _attr_name = "Bass"
    _attr_icon = "mdi:tune-vertical"
    _attr_mode = NumberMode.SLIDER
    _attr_native_step = 1.0

    def __init__(self, coordinator: StRebornCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        version = coordinator.data.get("version", {})
        info = coordinator.data.get("settings", {}).get("info", {})
        bass = coordinator.data.get("settings", {}).get("bass", {})
        device_id = version.get("boxDeviceID") or info.get("deviceID") or entry.entry_id

        self._attr_unique_id = f"{device_id}_bass"
        self._attr_native_min_value = float(bass.get("min", -9))
        self._attr_native_max_value = float(bass.get("max", 0))
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, device_id)})

    @property
    def native_value(self) -> float | None:
        val = self.coordinator.data.get("settings", {}).get("bass", {}).get("actual")
        return float(val) if val is not None else None

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.client.set_bass(int(value))
        await self.coordinator.async_request_refresh()
