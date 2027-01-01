"""Constants for the em6 Carbon Intensity integration."""

from homeassistant.const import Platform

DOMAIN = "em6_carbon"
API_URL = "https://api.em6.co.nz/ords/em6/data_api/current_carbon_intensity/"
UPDATE_INTERVAL_MINUTES = 15
PLATFORMS = [Platform.SENSOR]
