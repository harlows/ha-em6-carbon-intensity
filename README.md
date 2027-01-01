# NZ Carbon Intensity (em6)

A Home Assistant custom integration for New Zealand electricity carbon-intensity data published by [Energy Market Services (em6)](https://www.em6.co.nz/).

The integration currently provides the latest national trading-period values. It does not calculate or forecast carbon intensity; values are reported by em6.

## Features

- No API key or account required.
- One coordinated API request updates all entities.
- Polls every 15 minutes (the source data is published in half-hourly trading periods).
- Exposes the latest carbon intensity, renewable generation share, recent change, 24-hour range, monthly and annual averages, and annual percentile.
- Includes source timestamp and trading-period metadata on the main carbon-intensity sensor.

## Sensors

| Entity name | em6 field | Unit |
|---|---|---|
| NZ Carbon Intensity | `nz_carbon_gkwh` | gCO2/kWh |
| NZ Renewable Generation | `nz_renewable` | % |
| NZ Previous Carbon Intensity | `nz_carbon_gkwh_prev` | gCO2/kWh |
| NZ Carbon Intensity Change | `nz_carbon_change_gkwh` | gCO2/kWh |
| NZ Carbon Intensity 24h Minimum | `min_24hrs_gkwh` | gCO2/kWh |
| NZ Carbon Intensity 24h Maximum | `max_24hrs_gkwh` | gCO2/kWh |
| NZ Carbon Intensity Monthly Average | `current_month_avg_gkwh` | gCO2/kWh |
| NZ Carbon Intensity Annual Average | `current_year_avg_gkwh` | gCO2/kWh |
| NZ Carbon Intensity Annual Percentile | `pct_current_year_gkwh` | % |

The annual percentile is exposed as provided by em6; it is not a renewable percentage.

## Installation

### HACS (custom repository)

1. In HACS, open **Integrations**.
2. Open the three-dot menu and choose **Custom repositories**.
3. Add this GitHub repository URL and select **Integration** as the category.
4. Install **NZ Carbon Intensity (em6)**.
5. Restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration**.
7. Search for **NZ Carbon Intensity (em6)**.

### Manual

1. Copy `custom_components/em6_carbon` into the `custom_components` directory in your Home Assistant configuration.
2. Restart Home Assistant.
3. Add **NZ Carbon Intensity (em6)** from **Settings → Devices & services**.

## Data source and methodology

Data is retrieved from:

`https://api.em6.co.nz/ords/em6/data_api/current_carbon_intensity/`

The integration selects the newest record in the API's `items` array by its timestamp. The source currently returns the latest three half-hourly trading periods.

Carbon intensity and renewable share are presented as em6 publishes them. Different electricity-carbon services may use different accounting boundaries (for example, operational emissions versus lifecycle emissions), so their values should not automatically be expected to match.

## Development

The integration uses Home Assistant's `DataUpdateCoordinator` and the shared Home Assistant aiohttp session. No additional Python package dependencies are required.

## Disclaimer

This integration is an independent community project and is not affiliated with or endorsed by Energy Market Services, Transpower, or Electricity Authority New Zealand. Check the source provider's documentation for definitions and methodology.

## License

MIT. See [LICENSE](LICENSE).
