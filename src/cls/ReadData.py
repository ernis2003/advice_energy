from pandas    import json_normalize, DatetimeIndex
from typing    import cast

import pandas as pd
import httpx as http
import asyncio as asyncio

from datetime import datetime
from httpx import Response

from cls.Utils import Utils
from cls.Cache import CacheData

class MeteoDataReader:

    MAX_ASYNC_TASKS        = 5
    REQUEST_DELAY_SECONDS  = 5

    def __init__(self, place_code: str, api_url: str) -> None:
        self.station_code = place_code
        self.api_url    = Utils.validate_api_url(api_url)
        self.semaphore  = asyncio.Semaphore(value=self.MAX_ASYNC_TASKS)

        self.cache : CacheData = CacheData()

    async def read_historical_data(self, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        if start_date < end_date and start_date != end_date:
            list_dates: DatetimeIndex = Utils.generate_list_dates(start_date, end_date)

            (cached_frames, dates_to_fetch) = self.cache.select_uncached_dates(self.station_code, list_dates)

            async with http.AsyncClient(timeout=10.0) as client:
                tasks = [
                    self._fetch_historical_date(
                        client,
                        self.semaphore,
                        date=date
                    ) for date in dates_to_fetch
                ]

                print(f"Total tasks count: {len(tasks)}")
                results = await asyncio.gather(*tasks)

            #Processing fetched results

            fetched_frames: list[pd.DataFrame] = []

            for date, daily_observations in zip(dates_to_fetch, results):
                daily_df = pd.DataFrame(daily_observations)

                if daily_df.empty:
                    continue

                filename = f"{self.station_code}_"f"{date.strftime('%Y-%m-%d')}.csv"
                await self.cache.write_csv(filename, daily_df)
                fetched_frames.append(daily_df)

            all_frames = cached_frames + fetched_frames

            if not all_frames:
                return pd.DataFrame()

            historical_df = pd.concat(all_frames, ignore_index=True)
            
            return self._set_datetime_index(
                    historical_df,
                    "observationTimeUtc"
                )

        return pd.DataFrame()

    def _set_datetime_index(self, df: pd.DataFrame, time_column: str) -> pd.DataFrame:
        df[time_column] = pd.to_datetime(df[time_column], format="mixed", utc=True)

        df[time_column] = (
            df[time_column]
            .dt.tz_convert("Europe/Vilnius")
        )

        return df.set_index(time_column)
    
    def read_forecast_data(self) -> pd.DataFrame:
        place_forecast_api = f"{self.api_url}/places/{self.station_code}/forecasts"

        #Get place forecast data and type
        response_df: pd.DataFrame            = self.fetch_data(place_forecast_api)

        place_forecast: list[dict[str, str]] = cast(list[dict[str, str]], response_df.loc[0, 'forecastTypes'])
        forecast_type: str                   = place_forecast[0]['type']

        #Extract forecast data
        place_forecast_df : pd.DataFrame        = self.fetch_data(f"{place_forecast_api}/{forecast_type}")
        forecast_list : list[dict[str, object]] = cast(list[dict[str, object]], place_forecast_df.loc[0, "forecastTimestamps"])
        forecast_df                             = pd.DataFrame(forecast_list)

        return self._set_datetime_index(forecast_df, "forecastTimeUtc")

    async def _fetch_historical_date(self, client: http.AsyncClient, semaphore: asyncio.Semaphore, date: pd.Timestamp) -> list[dict[str, object]]:
        date_str = date.strftime("%Y-%m-%d")
        url = (
            f"{self.api_url}/stations/"
            f"{self.station_code}/observations/{date_str}"
        )

        print(f"Requesting data for: {url}")
        async with semaphore:
            response = await client.get(url=url)
            response.raise_for_status()

            await asyncio.sleep(self.REQUEST_DELAY_SECONDS)

        data = response.json()
        return data['observations']

    def fetch_data(self, url_to_read: str) -> pd.DataFrame:
        if self.station_code == "":
            return pd.DataFrame({})
        response_data: Response = http.get(url=url_to_read, timeout=10)
        response_data.raise_for_status()
        response_json = response_data.json()
        return json_normalize(response_json)

    @staticmethod
    def interpolate_values(temperature: pd.Series, interpolation_rule: str = "linear") -> pd.Series:
        return temperature.resample("5min").asfreq().interpolate(interpolation_rule)
    