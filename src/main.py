from cls.ReadData import MeteoDataReader
import pandas as pd
from datetime import datetime
import asyncio
from dateutil.relativedelta import relativedelta
from cls.Visualisations import VisualizeData

FORECAST_PLACE_CODE = "vilnius"
HISTORICAL_PLACE_CODE = "vilniaus-ams"
BASE_PLACES_API_URL = "https://api.meteo.lt/v1/"

async def main():
    # First Task
    forecast_reader = MeteoDataReader(FORECAST_PLACE_CODE, BASE_PLACES_API_URL)
    forecast_week = forecast_reader.read_forecast_data()
    # print(forecast_week.head())

    end_date   = datetime.now()
    start_date = end_date - relativedelta(years=1)
    historical_reader = MeteoDataReader(HISTORICAL_PLACE_CODE, BASE_PLACES_API_URL)
    historical_df: pd.DataFrame = await historical_reader.read_historical_data(start_date, end_date)
    # print(historical_df.head())

    #Second Task
    visualization = VisualizeData(historical_df)
    visualization.avg_year_temperature_humidity()
    visualization.print_day_night_avg_temp()
    visualization.plot_forecast_weekend_raining()

    # Third Task
    end_date   = datetime.now()
    start_date = end_date - relativedelta(weeks=1)
    historical_week: pd.DataFrame = await historical_reader.read_historical_data(start_date, end_date)
    visualization = VisualizeData.visualize_past_forecast_temp(historical_week, forecast_week)

    # Fourth Task
    temperature = historical_df["airTemperature"]
    interpolated_df = MeteoDataReader.interpolate_values(temperature)

    print(f"Interpolated df:\n{interpolated_df}")

if __name__ == "__main__":
    asyncio.run(main())