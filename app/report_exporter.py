
import pandas as pd
from openpyxl.styles import Font, PatternFill


def sanitize_excel_text(df):
    df = df.copy()

    dangerous_prefixes = ("=", "+", "-", "@")

    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].map(
            lambda value: (
                "'" + value
                if isinstance(value, str)
                and value.lstrip().startswith(dangerous_prefixes)
                else value
            )
        )

    return df


def export_report(df, summaries, output_path):
    """
    Export cleaned sales data and summaries to an Excel workbook.

    Worksheets:
    1. Clean Data: All cleaned transaction records.
    2. Summary: Product, monthly, and customer summaries.
    """

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:

        # 1. Export cleaned transaction data
        cleaned_df = sanitize_excel_text(df)

        cleaned_df.to_excel(
            writer,
            sheet_name="Clean Data",
            index=False
        )

        # Format Clean Data headers
        worksheet = writer.sheets["Clean Data"]

        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="174C35"
            )

        for column_cells in worksheet.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter

            for cell in column_cells:
                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))

            worksheet.column_dimensions[column_letter].width = max_length + 3

        for row_cells in worksheet.iter_rows():
            for cell in row_cells:
                if cell.value in ["Unit Price", "Total Sales"]:
                    for data_row in range(cell.row + 1, worksheet.max_row + 1):
                        value_cell = worksheet.cell(
                            row=data_row,
                            column=cell.column
                        )

                        if isinstance(value_cell.value, (int, float)):
                            value_cell.number_format = '#,##0.00'

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        # 2. Create the Summary worksheet
        worksheet = writer.book.create_sheet("Summary")

        row = 0

        # 3. Export all summaries into one worksheet
        for name, summary in summaries.items():

            safe_summary = sanitize_excel_text(summary)
            safe_name = sanitize_excel_text(
                pd.DataFrame({"name": [name]})
            )["name"].iloc[0]

            # Write the summary heading
            worksheet.cell(
                row=row + 1,
                column=1,
                value=safe_name.replace("_", " ").title()
            )

            heading_cell = worksheet.cell(row=row + 1, column=1)

            heading_cell.font = Font(
                bold=True,
                color="FFFFFF",
                size=12
            )

            heading_cell.fill = PatternFill(
                fill_type="solid",
                fgColor="174C35"
            )

            # Write the summary DataFrame below its heading
            safe_summary.to_excel(
                writer,
                sheet_name="Summary",
                index=False,
                startrow=row + 1
            )

            header_row = row + 2

            for cell in worksheet[header_row][:len(summary.columns)]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="174C35"
                )

            # Move down for the next summary
            row += len(summary) + 4
