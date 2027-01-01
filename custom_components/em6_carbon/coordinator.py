"""Data update coordinator for the em6 API."""

from __future__ import annotations

from datetime import timedelta
import logging

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API_URL, DOMAIN, UPDATE_INTERVAL_MINUTES

_LOGGER = logging.getLogger(__name__)


class Em6CarbonCoordinator(DataUpdateCoordinator[dict]):
    """Fetch and hold the latest em6 carbon intensity record."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=UPDATE_INTERVAL_MINUTES),
        )
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict:
        """Fetch the latest trading-period record from em6."""
        try:
            async with self._session.get(API_URL, timeout=aiohttp.ClientTimeout(total=15)) as response:
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Unable to retrieve em6 data: {err}") from err

        if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
            raise UpdateFailed("Unexpected response from the em6 API: missing items array")

        items = payload["items"]
        if not items:
            raise UpdateFailed("The em6 API returned no trading-period records")

        records = [item for item in items if isinstance(item, dict)]
        if not records:
            raise UpdateFailed("The em6 API returned no valid trading-period records")

        # The API currently returns the newest period first. Selecting by timestamp
        # also protects us if the service changes the order of its response.
        latest = max(records, key=lambda item: str(item.get("timestamp") or ""))
        if latest.get("nz_carbon_gkwh") is None:
            raise UpdateFailed("The latest em6 record has no carbon-intensity value")

        return latest
