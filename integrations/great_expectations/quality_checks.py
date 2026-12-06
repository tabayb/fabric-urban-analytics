import pandas as pd
import great_expectations as gx
from datetime import datetime, timezone

def run_quality_checks():
    df = pd.read_parquet("taxi_quality_sample.parquet")

    context = gx.get_context(mode="ephemeral")

    data_source = context.data_sources.add_pandas(
        name="taxi_source"
    )

    data_asset = data_source.add_dataframe_asset(
        name="silver_taxi_trips"
    )

    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        name="taxi_batch"
    )

    suite = gx.ExpectationSuite(
        name="taxi_quality_suite"
    )

    suite = context.suites.add(suite)

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="passenger_count"
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="tpep_pickup_datetime"
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="trip_distance",
            min_value=0
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnMeanToBeBetween(
            column="trip_distance",
            min_value=0,
            max_value=100
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="trip_duration_minutes",
            min_value=0,
            strict_min=True
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="PULocationID",
            min_value=1,
            max_value=265
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="tpep_dropoff_datetime"
        )
    )

    suite.add_expectation(
        gx.expectations.ExpectColumnQuantileValuesToBeBetween(
            column="trip_distance",
            quantile_ranges={
                "quantiles": [0.25, 0.5, 0.75, 0.95],
                "value_ranges": [
                    [0.5, 2],
                    [1, 4],
                    [2, 7],
                    [7, 20]
                ]
            }
        )
    )

    print("Suite:", suite.name)
    print("Total expectations:", len(suite.expectations))

    validation_definition = gx.ValidationDefinition(
        name="taxi_quality_validation",
        data=batch_definition,
        suite=suite
    )

    validation_definition = context.validation_definitions.add(
        validation_definition
    )

    validation_result = validation_definition.run(
        batch_parameters={"dataframe": df}
    )

    stats = validation_result.statistics

    checked_at = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC")
    
    report = [
        "📊 URBAN ANALYTICS",
        "DATA QUALITY REPORT",
        "",
        f"Checked at: {checked_at}",
        "Source: Microsoft Fabric",
        "Layer: Silver",
        "Dataset: silver_taxi_trips_v2",
        "Mode: Random sample (local snapshot)",
        f"Total rows: {len(df):,}",
        "",
        f"Total checks: {stats['evaluated_expectations']}",
        f"Passed: {stats['successful_expectations']}",
        f"Failed: {stats['unsuccessful_expectations']}",
        f"Success rate: {stats['success_percent']:.2f}%",
        "",
        "━━━━━━━━━━━━━━━━━━",
        ""
    ]

    rule_names = {
        "expect_column_values_to_not_be_null": "Completeness",
        "expect_column_values_to_be_between": "Value range",
        "expect_column_mean_to_be_between": "Mean value",
        "expect_column_quantile_values_to_be_between": "Distribution"
    }

    for result in validation_result.results:
        config = result.expectation_config

        column = config.kwargs["column"]
        rule = config.to_json_dict()["type"]
        status = "✅ PASS" if result.success else "❌ FAIL"

        report.append(f"{status} | {column}")
        report.append(f"Rule: {rule_names.get(rule, rule)}")

        if not result.success:
            count = result.result.get("unexpected_count")
            percent = result.result.get("unexpected_percent")
            observed = result.result.get("observed_value")

            if count is not None:
                report.append(f"Invalid rows: {count}")

            if percent is not None:
                report.append(f"Invalid percentage: {percent:.2f}%")

            if observed is not None:
                report.append(f"Observed value: {observed}")

        report.append("")

    return "\n".join(report)

if __name__ == "__main__":
    print(run_quality_checks())