import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt
from pandas import Index
from typing import Any

class VisualizeData:
    def __init__(self, df: pd.DataFrame, smoothing_value: int = 15) -> None:
        self.cols_to_analyze = ['airTemperature', 'relativeHumidity']
        self.smoothing_value = smoothing_value
        self.data_dict: dict[str, str | Index[Any]] = {
            "x_axis_index": "",
            "y_axis_name": "",
            "x_label": "",
            "y_label": "",
            "title": ""
        }

        missing_columns = [col for col in self.cols_to_analyze if col not in df.columns]

        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        self.df = df

    def avg_year_temperature_humidity(self) -> None:
        daily_avg = (
            self.df[
                ["airTemperature", "relativeHumidity"]
            ]
            .resample("D")
            .mean()
        )

        self.data_dict["x_axis_index"] = daily_avg.index
        self.data_dict["y_axis_name"] = "airTemperature"
        self.data_dict["x_label"] = "Date"
        self.data_dict["y_label"] = "Average day temperature (C)"
        self.data_dict["title"] = "Daily Average Temperature"

        self.plot_line(True, daily_avg, self.data_dict)

        self.data_dict["y_axis_name"] = "relativeHumidity"
        self.data_dict["y_label"] = "Average relative humidity (%)"
        self.data_dict["title"] = "Daily Average Relative Humidity"

        self.plot_line(True, daily_avg, self.data_dict)

        avg_temperature = self.df["airTemperature"].mean()
        avg_humidity = self.df["relativeHumidity"].mean()

        print(f"Average yearly temperature: {avg_temperature:.2f} C")
        print(f"Average yearly humidity: {avg_humidity:.2f} %")

    def print_day_night_avg_temp(self) -> None:
        day_df = self.df.between_time("08:00", "20:00", inclusive="left")
        night_df = self.df.between_time("20:00", "08:00", inclusive="left")

        day_avg = day_df[["airTemperature"]].resample("D").mean()
        night_avg = night_df[["airTemperature"]].resample("D").mean()

        fig, ax = plt.subplots(figsize=(12, 6))

        sns.lineplot(data=day_avg, x=day_avg.index, y="airTemperature", ax=ax, label="Day average", color="orange")
        sns.lineplot(data=night_avg, x=night_avg.index, y="airTemperature", ax=ax, label="Night average", color="blue")

        ax.set_xlabel("Date")
        ax.set_ylabel("Average temperature (°C)")
        ax.set_title("Daily Average Day vs Night Temperature")
        ax.grid(True)
        ax.legend()

        fig.tight_layout()
        plt.savefig("last_picture.png")
        plt.show()

    def plot_forecast_weekend_raining(self) -> None:
        RAIN_CONDITIONS = ["rain", "light-rain", "rain-at-times", "rain-showers", "light-rain-at-times", "heavy-rain", "thunderstorms", "freezing-rain"]

        weekend_df = self.df[self.df.index.dayofweek >= 5].copy()

        weekend_df["is_raining"] = weekend_df["conditionCode"].isin(RAIN_CONDITIONS)
        weekend_df["week"] = weekend_df.index.to_period("W")

        rain_by_weekend = weekend_df.groupby("week")["is_raining"].any().astype(int)
        rainy_weekends = rain_by_weekend.sum()

        plot_df = rain_by_weekend.reset_index()
        plot_df["week"] = plot_df["week"].dt.start_time

        fig, ax = plt.subplots(figsize=(14, 6))

        sns.barplot(data=plot_df, x="week", y="is_raining", ax=ax)

        ax.set_xlabel("Weekend")
        ax.set_ylabel("Rain forecast")
        ax.set_title(f"Total rainy weekends: {rainy_weekends}")
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["No rain", "Rain"])
        ax.tick_params(axis="x", rotation=90)

        fig.tight_layout()
        plt.savefig("last_picture.png")
        plt.show()

    def plot_line(self, print_smooth_line: bool, df_data: pd.DataFrame, other_data: dict[str, str | Index]) -> None:
        if print_smooth_line:
            smooth_avg = df_data.rolling(
                            window=self.smoothing_value,
                            center=True
                        ).mean()
            
            sns.lineplot(
                data=smooth_avg,
                x=other_data['x_axis_index'],
                y=other_data['y_axis_name'],
                color="red",
                linewidth=2.5
            )

        sns.lineplot(
            data=df_data,
            x=other_data['x_axis_index'],
            y=other_data['y_axis_name'],
            color="indigo",
            linewidth=1
        )

        plt.xlabel(other_data['x_label'])
        plt.ylabel(other_data['y_label'])
        plt.title(other_data['title'])
        plt.grid()
        plt.savefig("last_picture.png")
        plt.show()

    @staticmethod
    def visualize_past_forecast_temp(old_week: pd.DataFrame, forecast_week: pd.DataFrame) -> None:
        old_week_temp = old_week[["airTemperature"]]
        forecast_week_temp = forecast_week[["airTemperature"]]

        fig, ax = plt.subplots(figsize=(12, 6))

        sns.lineplot(data=old_week_temp, x=old_week_temp.index, y="airTemperature", ax=ax, label="Old week", color="orange")
        sns.lineplot(data=forecast_week_temp, x=forecast_week_temp.index, y="airTemperature", ax=ax, label="Upcoming week", color="blue")

        ax.set_xlabel("Date")
        ax.set_ylabel("Temperature (°C)")
        ax.set_title("Previous Week VS Upcoming Week")
        ax.grid()
        ax.legend()

        fig.tight_layout()
        plt.savefig("last_picture.png")
        plt.show()