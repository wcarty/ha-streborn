"""Async API client for ST Reborn."""

from __future__ import annotations

import asyncio
from typing import Any
import xml.etree.ElementTree as ET

import aiohttp


class StRebornError(Exception):
    """Base exception for ST Reborn API errors."""


class StRebornConnectionError(StRebornError):
    """Connection error talking to ST Reborn."""


class StRebornClient:
    """Async HTTP client for ST Reborn agent on port 8888."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        port: int = 8888,
        timeout: int = 8,
    ) -> None:
        self._session = session
        self._base_url = f"http://{host}:{port}"
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def _request(
        self,
        method: str,
        path: str,
        json_data: dict[str, Any] | None = None,
        expect_json: bool = True,
    ) -> Any:
        url = f"{self._base_url}{path}"
        try:
            async with self._session.request(
                method, url, json=json_data, timeout=self._timeout
            ) as resp:
                resp.raise_for_status()
                if not expect_json:
                    return await resp.text()
                text = await resp.text()
                if not text.strip():
                    return {}
                return await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise StRebornConnectionError(f"Error calling {url}: {err}") from err

    async def get_version(self) -> dict[str, Any]:
        """Get agent version and device identity."""
        return await self._request("GET", "/api/agent/version")

    async def get_settings(self) -> dict[str, Any]:
        """Get speaker info, volume, bass, and sources."""
        return await self._request("GET", "/api/box/settings")

    async def get_now_playing(self) -> dict[str, Any]:
        """Get and parse XML /api/status into a clean dictionary."""
        raw = await self._request("GET", "/api/status", expect_json=False)
        result: dict[str, Any] = {
            "source": "",
            "source_account": "",
            "play_status": "",
            "track": None,
            "artist": None,
            "album": None,
            "art": None,
            "station_name": None,
        }
        try:
            root = ET.fromstring(raw)
        except ET.ParseError:
            return result

        result["source"] = root.attrib.get("source", "")
        content = root.find("ContentItem")
        if content is not None:
            result["source_account"] = content.attrib.get("sourceAccount", "")
            item_name = content.findtext("itemName")
            if item_name:
                result["station_name"] = item_name

        result["play_status"] = root.findtext("playStatus") or ""
        result["track"] = root.findtext("track")
        result["artist"] = root.findtext("artist")
        result["album"] = root.findtext("album")
        art = root.find("art")
        if art is not None and art.text and art.attrib.get("artImageStatus") != "INVALID":
            result["art"] = art.text.strip()
        return result

    async def set_power(self, on: bool) -> None:
        await self._request("POST", "/api/box/power", {"on": on}, expect_json=False)

    async def set_volume(self, value: int) -> None:
        await self._request("PUT", "/api/box/volume", {"value": int(value)}, expect_json=False)

    async def set_mute(self, muted: bool) -> None:
        await self._request("POST", "/api/box/mute", {"muted": muted}, expect_json=False)

    async def set_bass(self, value: int) -> None:
        await self._request("PUT", "/api/box/bass", {"value": int(value)}, expect_json=False)

    async def set_source(self, source: str, source_account: str = "") -> None:
        await self._request(
            "PUT",
            "/api/box/source",
            {"source": source, "sourceAccount": source_account},
            expect_json=False,
        )

    async def play_pause(self, pause: bool) -> None:
        await self._request("POST", "/api/pause" if pause else "/api/resume", expect_json=False)

    async def stop(self) -> None:
        await self._request("POST", "/api/stop", expect_json=False)

    async def next_track(self) -> None:
        await self._request("POST", "/api/next", expect_json=False)

    async def prev_track(self) -> None:
        await self._request("POST", "/api/prev", expect_json=False)

    async def identify(self) -> None:
        await self._request("POST", "/api/box/identify", expect_json=False)

    async def restart(self) -> None:
        await self._request("POST", "/api/box/restart", expect_json=False)
