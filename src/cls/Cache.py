import asyncio
import pandas as pd
from pandas import DatetimeIndex
import os
from datetime import datetime
from pathlib import Path

class CacheData:

    def __init__(self, cache_dirr_name: str = "Cache") -> None:
        src_dir = Path(__file__).resolve().parent.parent

        self.cache_dirr_name : str = cache_dirr_name
        self.folder_path = src_dir / cache_dirr_name
        self.folder_path.mkdir(parents=True, exist_ok=True)
    
    async def write_csv(self, filename: str, df: pd.DataFrame):
        target_path: str = self.folder_path + "/" + filename
        df_to_save = df.copy()

        if "observationTimeUtc" in df_to_save.columns:
            df_to_save["observationTimeUtc"] = pd.to_datetime(
                df_to_save["observationTimeUtc"],
                utc=True
            ).dt.tz_convert("Europe/Vilnius")

        await asyncio.to_thread(df_to_save.to_csv, target_path, index=False)

    def create_cache_file_if_not_exists(self, cache_dirr_path: str) -> str:
        if not os.path.exists(cache_dirr_path):
            os.mkdir(cache_dirr_path)
        return cache_dirr_path

    def select_uncached_dates(self, station_code: str, list_dates: DatetimeIndex) -> tuple[list[pd.DataFrame], list[pd.Timestamp]]:
        cached_frames: list[pd.DataFrame] = []
        dates_to_fetch: list[pd.Timestamp] = []

        for date in list_dates:
            observation_date = date.strftime("%Y-%m-%d")
            filename = (
                f"{station_code}_{observation_date}.csv"
            )

            if self.file_already_exists(filename):
                cached_frames.append(
                    self.read_csv(filename)
                )
            else:
                dates_to_fetch.append(date)
        return (cached_frames, dates_to_fetch)

    def file_already_exists(self, filename: str) -> bool:
        return os.path.exists(f"{self.folder_path}/{filename}")

    def read_csv(self, filename: str) -> pd.DataFrame:
        return pd.read_csv(f"{self.folder_path}/{filename}")

    def read_cached_data(self, start_date: datetime | None = None, end_date: datetime | None = None) -> pd.DataFrame:
        files_list = os.listdir(self.folder_path)

        final_df: pd.DataFrame = pd.DataFrame()

        for file_name in files_list:
            file_data: pd.DataFrame = self.read_csv(file_name)
            final_df = pd.concat([final_df, file_data], axis=1)

        return final_df