"""Config flow for SoundTouch Reborn."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import StRebornClient, StRebornConnectionError
from .const import CONF_HOST, CONF_PORT, DEFAULT_PORT, DOMAIN


class StRebornConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for SoundTouch Reborn."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = int(user_input[CONF_PORT])
            session = async_get_clientsession(self.hass)
            client = StRebornClient(session, host, port)

            try:
                info = await client.get_version()
            except StRebornConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                device_id = info.get("boxDeviceID") or info.get("deviceID") or host
                title = info.get("friendlyName") or f"SoundTouch ({host})"
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=title,
                    data={CONF_HOST: host, CONF_PORT: port},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
