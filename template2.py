import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Any, Dict, List
import yaml


# Adjust our Result class to handle DataFrame operations
class Result:
    # ... (keep the existing methods)

    def to_dataframe(self) -> pd.DataFrame:
        if self.is_success and isinstance(self.value, pd.DataFrame):
            return self.value
        return pd.DataFrame()


# Data loading and processing functions
@monadic
def load_user_data(file_path: str) -> pd.DataFrame:
    return pd.read_csv(file_path)


@monadic
def process_training_data(df: pd.DataFrame) -> pd.DataFrame:
    # Process training data (e.g., calculate completion rates, time spent)
    df["completion_rate"] = df["completed_modules"] / df["total_modules"]
    df["time_spent_hours"] = df["time_spent_minutes"] / 60
    return df


@monadic
def process_search_data(df: pd.DataFrame) -> pd.DataFrame:
    # Process search data (e.g., calculate search frequency, popular terms)
    df["search_frequency"] = df.groupby("user_id")["search_term"].transform("count")
    return df


# Insight generation functions
@monadic
def generate_training_insights(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "avg_completion_rate": df["completion_rate"].mean(),
        "avg_time_spent": df["time_spent_hours"].mean(),
        "top_completed_modules": df["module_name"].value_counts().head(5).to_dict(),
    }


@monadic
def generate_search_insights(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "avg_searches_per_user": df["search_frequency"].mean(),
        "top_search_terms": df["search_term"].value_counts().head(10).to_dict(),
    }


# Visualization functions
def plot_completion_rates(df: pd.DataFrame):
    fig = px.histogram(
        df, x="completion_rate", nbins=20, title="Distribution of Completion Rates"
    )
    return fig


def plot_search_frequency(df: pd.DataFrame):
    fig = px.bar(df["search_term"].value_counts().head(10), title="Top 10 Search Terms")
    return fig


# Main processor for handling both training and search data
class UserInsightProcessor:
    def __init__(self, config_path: str):
        self.config = load_config(config_path)
        self.training_pipeline = Pipeline(
            [process_training_data, generate_training_insights]
        )
        self.search_pipeline = Pipeline([process_search_data, generate_search_insights])

    def process_training_data(self, data: pd.DataFrame) -> Result:
        return self.training_pipeline.execute(data)

    def process_search_data(self, data: pd.DataFrame) -> Result:
        return self.search_pipeline.execute(data)


def main():
    st.title("User Insights Dashboard")

    # Load configuration
    config = load_config("config.yaml")

    # Initialize processor
    processor = UserInsightProcessor(config["processor_config"])

    # File upload for training data
    training_file = st.file_uploader("Upload Training Data CSV", type="csv")
    if training_file is not None:
        training_data = load_user_data(training_file)
        training_insights = processor.process_training_data(training_data.value)

        if training_insights.is_success:
            st.header("Training Insights")
            insights = training_insights.value
            st.metric(
                "Average Completion Rate", f"{insights['avg_completion_rate']:.2%}"
            )
            st.metric("Average Time Spent", f"{insights['avg_time_spent']:.2f} hours")

            st.subheader("Top Completed Modules")
            st.table(
                pd.DataFrame(
                    list(insights["top_completed_modules"].items()),
                    columns=["Module", "Completion Count"],
                )
            )

            st.plotly_chart(plot_completion_rates(training_data.value))
        else:
            st.error(f"Error processing training data: {training_insights.error}")

    # File upload for search data
    search_file = st.file_uploader("Upload Search Data CSV", type="csv")
    if search_file is not None:
        search_data = load_user_data(search_file)
        search_insights = processor.process_search_data(search_data.value)

        if search_insights.is_success:
            st.header("Search Behavior Insights")
            insights = search_insights.value
            st.metric(
                "Average Searches per User", f"{insights['avg_searches_per_user']:.2f}"
            )

            st.subheader("Top Search Terms")
            st.table(
                pd.DataFrame(
                    list(insights["top_search_terms"].items()),
                    columns=["Search Term", "Frequency"],
                )
            )

            st.plotly_chart(plot_search_frequency(search_data.value))
        else:
            st.error(f"Error processing search data: {search_insights.error}")

    # Add interactive elements
    if st.checkbox("Show Raw Data"):
        st.subheader("Raw Training Data")
        if "training_data" in locals():
            st.dataframe(training_data.value)
        st.subheader("Raw Search Data")
        if "search_data" in locals():
            st.dataframe(search_data.value)

    # Add custom date range filter
    if "training_data" in locals() and "search_data" in locals():
        st.sidebar.header("Date Range Filter")
        min_date = min(
            training_data.value["date"].min(), search_data.value["date"].min()
        )
        max_date = max(
            training_data.value["date"].max(), search_data.value["date"].max()
        )
        start_date = st.sidebar.date_input("Start Date", min_date)
        end_date = st.sidebar.date_input("End Date", max_date)

        if start_date and end_date:
            filtered_training = training_data.value[
                (training_data.value["date"] >= start_date)
                & (training_data.value["date"] <= end_date)
            ]
            filtered_search = search_data.value[
                (search_data.value["date"] >= start_date)
                & (search_data.value["date"] <= end_date)
            ]

            st.subheader("Filtered Insights")
            st.write(f"Showing data from {start_date} to {end_date}")
            st.plotly_chart(plot_completion_rates(filtered_training))
            st.plotly_chart(plot_search_frequency(filtered_search))


def load_config(file_path):
    with open(file_path, "r") as file:
        return yaml.safe_load(file)


if __name__ == "__main__":
    main()
