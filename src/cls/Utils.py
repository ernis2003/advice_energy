from urllib.parse import urlparse
from datetime import datetime
import pandas as pd
from pandas import DatetimeIndex

class Utils:

    @staticmethod
    def validate_api_url(passed_url: str) -> str:
            api_url = passed_url.strip()
    
            if not api_url:
                raise ValueError("API URL cannot be empty")
    
            parsed_url = urlparse(api_url)
    
            if parsed_url.scheme not in ['http', 'https']:
                raise ValueError("API URL must use http or https connection type")
    
            if not parsed_url.netloc:
                raise ValueError("API URL is not valid")
    
            return api_url.rstrip("/")

    @staticmethod
    def generate_list_dates(start_date: datetime, end_date: datetime) -> DatetimeIndex:
        date_list = pd.date_range(start=start_date, end=end_date)
        return date_list

    @staticmethod
    def save_df_to_csv(df: pd.DataFrame) -> bool:
        return True

    @staticmethod
    def create_cache_folder() -> bool:
        return True