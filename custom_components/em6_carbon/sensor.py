"""Sensor platform for em6 Carbon Intensity."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import Em6CarbonCoordinator


@dataclass(frozen=True, kw_only=True)
class Em6SensorDescription(SensorEntityDescription):
    """Describe an em6 sensor."""


SENSORS: tuple[Em6SensorDescription, ...] = (
    Em6SensorDescription(
        key="nz_carbon_gkwh",
        name="NZ Carbon Intensity",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:molecule-co2",
    ),
    Em6SensorDescription(
        key="nz_renewable",
        name="NZ Renewable Generation",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        icon="mdi:leaf",
    ),
    Em6SensorDescription(
        key="nz_carbon_gkwh_prev",
        name="NZ Previous Carbon Intensity",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:history",
    ),
    Em6SensorDescription(
        key="nz_carbon_change_gkwh",
        name="NZ Carbon Intensity Change",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        icon="mdi:chart-line",
    ),
    Em6SensorDescription(
        key="min_24hrs_gkwh",
        name="NZ Carbon Intensity 24h Minimum",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:arrow-down",
    ),
    Em6SensorDescription(
        key="max_24hrs_gkwh",
        name="NZ Carbon Intensity 24h Maximum",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:arrow-up",
    ),
    Em6SensorDescription(
        key="current_month_avg_gkwh",
        name="NZ Carbon Intensity Monthly Average",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:calendar-month",
    ),
    Em6SensorDescription(
        key="current_year_avg_gkwh",
        name="NZ Carbon Intensity Annual Average",
        native_unit_of_measurement="gCO2/kWh",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:calendar",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up em6 sensors."""
    coordinator: Em6CarbonCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Em6CarbonSensor(coordinator, entry, description)
        for description in SENSORS
    )


class Em6CarbonSensor(CoordinatorEntity[Em6CarbonCoordinator], SensorEntity):
    """Representation of one em6 data value."""

    entity_description: Em6SensorDescription

    def __init__(
        self,
        coordinator: Em6CarbonCoordinator,
        entry: ConfigEntry,
        description: Em6SensorDescription,
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, "new_zealand")},
            name="New Zealand Electricity",
            manufacturer="Energy Market Services (em6)",
            model="New Zealand electricity market data",
        )

    @property
    def native_value(self) -> float | None:
        """Return the latest value from em6."""
        value = self.coordinator.data.get(self.entity_description.key)
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @property
    def extra_state_attributes(self) -> dict:
        """Expose source trading-period metadata on the main sensor."""
        if self.entity_description.key != "nz_carbon_gkwh":
            return {}

        data = self.coordinator.data
        return {
            "source": "em6 (Energy Market Services)",
            "timestamp": data.get("timestamp"),
            "trading_date": data.get("trading_date"),
            "trading_period": data.get("trading_period"),
            "carbon_emissions_tonnes": data.get("nz_carbon_t"),
            "pct_current_year_gkwh": data.get("pct_current_year_gkwh"),
            "methodology": "Operational generation emissions; as published by em6",
        }
