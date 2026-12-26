from app.file_reader import read_sales_files
from app.data_cleaner import (
    calculate_total_sales,
    clean_numbers,
    clean_text_fields,
    flag_missing_values,
    remove_duplicates,
    standardize_dates,
    validate_required_columns,
)
from app.summarizer import generate_summaries
from app.report_exporter import export_report
from app.logger import get_logger


logger = get_logger()


def run_pipeline(
        input_folder="data/input",
        output_path="data/output/sales_report.xlsx",
        ):
    logger.info("Sales report application started.")
    try:
        df = read_sales_files(input_folder)
        logger.info(f"Loaded {len(df)} records from input files.")

        df = validate_required_columns(df)
        logger.info("Required columns validated successfully.")

        df = clean_text_fields(df)
        df = standardize_dates(df)
        invalid_date_count = df.attrs.get("invalid_date_count", 0)
        logger.warning(
            (
                f"Could not standardize {invalid_date_count} "
                "non-empty date values."
            )
            if invalid_date_count
            else "All non-empty dates were standardized successfully."
        )
        df = clean_numbers(df)
        df, duplicates_removed = remove_duplicates(df)
        logger.info(f"Removed {duplicates_removed} duplicate records.")
        df, missing_count = flag_missing_values(df)
        logger.info(f"Flagged {missing_count} records with missing values.")
        df = calculate_total_sales(df)
        summaries = generate_summaries(df)
        logger.info("Starting Excel report generation.")
        export_report(df, summaries, output_path)
        logger.info(f"Excel report generated successfully: {output_path}")
        print("Report exported successfully")

    except Exception as e:
        logger.exception(f"An error occurred: {e}")
        raise


if __name__ == "__main__":
    run_pipeline()
