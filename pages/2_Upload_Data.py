
import streamlit as st
import pandas as pd
from db import get_connection
from utils.style import apply_styles


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | Upload Data",
    page_icon="📤",
    layout="wide"
)

apply_styles()


# =====================================
# LOGIN AND PERMISSION CHECK
# =====================================

if not st.session_state.get("logged_in"):
    st.warning("Please login to access this page.")
    st.stop()

if st.session_state.get("user_role") != "admin":
    st.error("Only administrators can upload sales data.")
    st.stop()


# =====================================
# PAGE HEADER
# =====================================

st.title("📤 Upload Sales Data")

st.write(
    "Import your sales records using an Excel or CSV file. "
    "Your uploaded records will be saved permanently in the database."
)

st.divider()


# =====================================
# DOWNLOAD SAMPLE TEMPLATE
# =====================================

st.subheader("Step 1: Download Sample Template")

sample_data = pd.DataFrame({
    "order_id": ["ORD101", "ORD102"],
    "order_date": ["2026-01-10", "2026-01-11"],
    "product": ["Laptop", "Mobile"],
    "category": ["Electronics", "Electronics"],
    "region": ["East", "West"],
    "quantity": [2, 1],
    "unit_price": [50000, 25000],
    "discount": [1000, 500],
    "sales": [99000, 24500],
    "cost": [80000, 20000],
    "profit": [19000, 4500],
    "customer_segment": ["Corporate", "Consumer"],
    "payment_method": ["UPI", "Card"]
})

template_bytes = sample_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download CSV Template",
    data=template_bytes,
    file_name="sales_template.csv",
    mime="text/csv"
)

st.caption(
    "Use the same column names when preparing your sales file."
)

st.divider()


# =====================================
# UPLOAD FILE
# =====================================

st.subheader("Step 2: Upload Your File")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx"]
)


# =====================================
# PROCESS UPLOADED FILE
# =====================================

if uploaded_file is not None:

    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        if df.empty:
            st.error("The uploaded file is empty.")
            st.stop()

        # Standardize column names
        df.columns = (
            df.columns.astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", "_", regex=True)
        )

        # Remove completely empty rows
        df = df.dropna(how="all").copy()

        if df.empty:
            st.error("The uploaded file does not contain any sales records.")
            st.stop()

        # Required columns
        required_columns = [
            "order_id",
            "order_date",
            "product",
            "category",
            "region",
            "quantity",
            "unit_price",
            "sales",
            "cost",
            "profit"
        ]

        # Optional columns
        optional_columns = [
            "discount",
            "customer_segment",
            "payment_method"
        ]

        # Check missing columns
        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            st.error(
                "Missing required columns: "
                + ", ".join(missing_columns)
            )
            st.stop()

        # Add optional columns if missing
        for column in optional_columns:
            if column not in df.columns:
                if column == "discount":
                    df[column] = 0
                else:
                    df[column] = ""

        # Keep only supported columns
        all_columns = required_columns + optional_columns
        df = df[all_columns].copy()

        # Clean text columns
        text_columns = [
            "order_id",
            "product",
            "category",
            "region",
            "customer_segment",
            "payment_method"
        ]

        for column in text_columns:
            df[column] = df[column].fillna("").astype(str).str.strip()

        # Convert numeric columns
        numeric_columns = [
            "quantity",
            "unit_price",
            "discount",
            "sales",
            "cost",
            "profit"
        ]

        for column in numeric_columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        # Convert dates
        parsed_dates = pd.to_datetime(
            df["order_date"],
            errors="coerce"
        )

        df["order_date"] = parsed_dates.dt.strftime("%Y-%m-%d")

        # =====================================
        # DATA VALIDATION
        # =====================================

        validation_errors = []

        # 1. Missing required values
        missing_value_mask = (
            df[required_columns].isna().any(axis=1)
        )

        if missing_value_mask.any():
            validation_errors.append(
                f"{missing_value_mask.sum()} row(s) contain missing or invalid required values."
            )

        # 2. Blank text fields
        blank_text_mask = (
            df[["order_id", "product", "category", "region"]]
            .eq("")
            .any(axis=1)
        )

        if blank_text_mask.any():
            validation_errors.append(
                f"{blank_text_mask.sum()} row(s) contain blank Order ID, Product, Category, or Region."
            )

        # 3. Invalid dates
        invalid_date_mask = parsed_dates.isna()

        if invalid_date_mask.any():
            validation_errors.append(
                f"{invalid_date_mask.sum()} row(s) contain invalid order dates."
            )

        # 4. Invalid numeric values
        invalid_numeric_mask = (
            df[numeric_columns].isna().any(axis=1)
        )

        if invalid_numeric_mask.any():
            validation_errors.append(
                f"{invalid_numeric_mask.sum()} row(s) contain invalid numeric values."
            )

        # 5. Negative or zero values
        invalid_amount_mask = (
            (df["quantity"] <= 0)
            | (df["unit_price"] < 0)
            | (df["discount"] < 0)
            | (df["sales"] < 0)
            | (df["cost"] < 0)
        )

        invalid_amount_mask = invalid_amount_mask.fillna(False)

        if invalid_amount_mask.any():
            validation_errors.append(
                f"{invalid_amount_mask.sum()} row(s) contain negative amounts or zero quantity."
            )

        # 6. Duplicate records inside uploaded file
        duplicate_mask = df.duplicated(
            subset=["order_id", "order_date", "product"],
            keep=False
        )

        if duplicate_mask.any():
            validation_errors.append(
                f"{duplicate_mask.sum()} row(s) contain duplicate transactions within the uploaded file."
            )

        # =====================================
        # DISPLAY UPLOAD PREVIEW
        # =====================================

        st.divider()
        st.subheader("Step 3: Preview Uploaded Data")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total records found: {len(df)}")

        # =====================================
        # VALIDATION RESULTS
        # =====================================

        st.divider()
        st.subheader("Step 4: Data Validation")

        if validation_errors:

            st.error("Data validation failed. Please correct your file.")

            for error in validation_errors:
                st.write("❌", error)

            st.warning(
                "You cannot import this file until all validation errors are corrected."
            )

        else:

            st.success(
                "All validation checks passed. Your data is ready to import."
            )

            # =====================================
            # IMPORT DATA INTO DATABASE
            # =====================================

            st.divider()
            st.subheader("Step 5: Import Data")

            if st.button(
                "📥 Import Sales Data",
                type="primary",
                use_container_width=True
            ):

                conn = None

                try:
                    conn = get_connection()
                    cursor = conn.cursor()

                    inserted_count = 0
                    skipped_count = 0

                    for _, row in df.iterrows():

                        cursor.execute(
                            """
                            SELECT id FROM sales
                            WHERE order_id = ?
                            AND order_date = ?
                            AND product = ?
                            """,
                            (
                                row["order_id"],
                                row["order_date"],
                                row["product"]
                            )
                        )

                        existing_record = cursor.fetchone()

                        if existing_record:
                            skipped_count += 1
                            continue

                        cursor.execute(
                            """
                            INSERT INTO sales (
                                order_id,
                                order_date,
                                product,
                                category,
                                region,
                                quantity,
                                unit_price,
                                discount,
                                sales,
                                cost,
                                profit,
                                customer_segment,
                                payment_method
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                row["order_id"],
                                row["order_date"],
                                row["product"],
                                row["category"],
                                row["region"],
                                int(row["quantity"]),
                                float(row["unit_price"]),
                                float(row["discount"]),
                                float(row["sales"]),
                                float(row["cost"]),
                                float(row["profit"]),
                                row["customer_segment"],
                                row["payment_method"]
                            )
                        )

                        inserted_count += 1

                    conn.commit()

                    st.success(
                        f"Successfully imported {inserted_count} record(s)!"
                    )

                    if skipped_count > 0:
                        st.warning(
                            f"{skipped_count} duplicate record(s) were skipped because they already exist in the database."
                        )

                    st.balloons()

                except Exception as e:

                    if conn is not None:
                        conn.rollback()

                    st.error(f"Import failed: {e}")

                finally:
                    if conn is not None:
                        conn.close()

    except Exception as e:

        st.error(
            f"Unable to read the uploaded file. Please check the file format. Details: {e}"
        )
