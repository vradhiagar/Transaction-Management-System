
import streamlit as st
import pandas as pd

from database import (
    initialize_database,
    add_transaction,
    get_all_transactions,
    get_transaction,
    update_transaction,
    delete_transaction,
    bulk_delete_transactions,
    TRANSACTION_TYPES,
    SERVICE_TYPES,
    STATUSES
)

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Transaction Management System",
    page_icon="💳",
    layout="wide"
)

initialize_database()


# ==================================================
# 2. CUSTOM CSS STYLING
# ==================================================

st.markdown("""
<style>

    .stApp {
        background-color: #111827;
    }

    [data-testid="stMetric"] {
        background-color: #1f2937;
        border: 1px solid #374151;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #d1d5db !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }

    h1, h2, h3 {
        color: #60a5fa;
    }

    [data-testid="stSidebar"] {
        background-color: #1f2937;
    }

    .stButton button {
        border-radius: 8px;
    }

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def load_data():

    records = get_all_transactions()

    columns = [
        "row_id",
        "id",
        "customer_name",
        "mobile_number",
        "amount",
        "transaction_type",
        "service_type",
        "status",
        "remark",
        "created_at",
        "updated_at"
    ]

    return pd.DataFrame(records, columns=columns)


def display_transactions(df):

    if df.empty:

        st.info("No transactions found.")

    else:

        st.dataframe(
            df.drop(columns=["row_id"]),
            use_container_width=True,
            hide_index=True
        )


def get_transaction_data(
    transaction_id,
    customer_name,
    mobile_number,
    amount,
    transaction_type,
    service_type,
    status,
    remark
):

    return {
        "id": transaction_id,
        "customer_name": customer_name,
        "mobile_number": mobile_number,
        "amount": amount,
        "transaction_type": transaction_type,
        "service_type": service_type,
        "status": status,
        "remark": remark
    }


def transaction_label(row_id):

    record = get_transaction(row_id)

    if record is None:
        return f"Record {row_id}"

    return (
        f"ID: {record[1]} | "
        f"{record[2]} | "
        f"₹{record[4]:,.2f}"
    )


# ==================================================
# 4. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("💳 Transaction Manager")

st.sidebar.caption(
    "Transaction Management & Data Analysis System"
)

menu = st.sidebar.radio(
    "Navigation",

    [
        "Dashboard",
        "Add Transaction",
        "All Transactions",
        "Search & Filters",
        "Update Transaction",
        "Delete Transactions",
        "Transaction Analytics"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Manage, monitor and analyse financial transactions."
)

df = load_data()


# ==================================================
# 5. DASHBOARD
# ==================================================

if menu == "Dashboard":

    st.title("📊 Transaction Dashboard")

    st.write(
        "Overview of all customer transactions."
    )

    total = len(df)

    successful = df[df["status"] == "SUCCESS"]
    failed = df[df["status"] == "FAILED"]
    pending = df[df["status"] == "PENDING"]

    total_amount = df["amount"].sum()
    success_amount = successful["amount"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Transactions",
        total
    )

    col2.metric(
        "Successful",
        len(successful)
    )

    col3.metric(
        "Failed",
        len(failed)
    )

    col4.metric(
        "Pending",
        len(pending)
    )

    st.divider()

    col5, col6 = st.columns(2)

    col5.metric(
        "Total Requested Amount",
        f"₹{total_amount:,.2f}"
    )

    col6.metric(
        "Successful Transaction Amount",
        f"₹{success_amount:,.2f}"
    )

    st.divider()

    st.subheader("Recent Transactions")

    display_transactions(df.head(10))


# ==================================================
# 6. ADD NEW TRANSACTION
# ==================================================

elif menu == "Add Transaction":

    st.title("➕ Add New Transaction")

    st.write(
        "Enter the details below to create a transaction record."
    )

    with st.form("add_transaction_form"):

        transaction_id = st.text_input(
            "Transaction ID"
        )

        customer_name = st.text_input(
            "Customer Name"
        )

        mobile_number = st.text_input(
            "Mobile Number",
            max_chars=10
        )

        amount = st.number_input(
            "Transaction Amount (₹)",
            min_value=0.0,
            value=100.0,
            step=1.0
        )

        col1, col2 = st.columns(2)

        with col1:

            transaction_type = st.selectbox(
                "Transaction Type",
                TRANSACTION_TYPES
            )

            service_type = st.selectbox(
                "Service Type",
                SERVICE_TYPES
            )

        with col2:

            status = st.selectbox(
                "Transaction Status",
                STATUSES
            )

            remark = st.text_input(
                "Remark"
            )

        submitted = st.form_submit_button(
            "Add Transaction",
            use_container_width=True
        )

        if submitted:

            data = get_transaction_data(
                transaction_id,
                customer_name,
                mobile_number,
                amount,
                transaction_type,
                service_type,
                status,
                remark
            )

            try:

                existing = df[
                    df["id"] == transaction_id.strip()
                ]

                add_transaction(data)

                st.success(
                    "Transaction added successfully!"
                )

                if not existing.empty:

                    st.warning(
                        "Duplicate Transaction ID detected. "
                        "The record has been saved for duplicate analysis."
                    )

                st.rerun()

            except ValueError as error:

                st.error(str(error))

            except Exception as error:

                st.error(
                    f"Unable to add transaction: {error}"
                )


# ==================================================
# 7. VIEW ALL TRANSACTIONS
# ==================================================

elif menu == "All Transactions":

    st.title("📋 All Transactions")

    st.write(
        f"Total transaction records: {len(df)}"
    )

    display_transactions(df)

    if not df.empty:

        csv_data = df.drop(
            columns=["row_id"]
        ).to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Transactions CSV",
            data=csv_data,
            file_name="transactions.csv",
            mime="text/csv"
        )


# ==================================================
# 8. SEARCH AND FILTER TRANSACTIONS
# ==================================================

elif menu == "Search & Filters":

    st.title("🔍 Search & Filter Transactions")

    search_id = st.text_input(
        "Search by Transaction ID"
    )

    search_name = st.text_input(
        "Search by Customer Name"
    )

    search_mobile = st.text_input(
        "Search by Mobile Number"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        status_filter = st.selectbox(
            "Filter by Status",
            ["ALL"] + STATUSES
        )

    with col2:

        type_filter = st.selectbox(
            "Filter by Transaction Type",
            ["ALL"] + TRANSACTION_TYPES
        )

    with col3:

        service_filter = st.selectbox(
            "Filter by Service",
            ["ALL"] + SERVICE_TYPES
        )

    st.subheader("Date and Amount Filters")

    date_range = st.date_input(
        "Select Date Range",
        value=(),
        key="filter_dates"
    )

    col4, col5 = st.columns(2)

    with col4:

        min_amount = st.number_input(
            "Minimum Amount",
            min_value=0.0,
            value=0.0
        )

    with col5:

        max_amount = st.number_input(
            "Maximum Amount",
            min_value=0.0,
            value=10000000.0
        )

    if st.button(
        "Apply Filters",
        use_container_width=True
    ):

        result = df.copy()

        if search_id:

            result = result[
                result["id"].str.contains(
                    search_id,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if search_name:

            result = result[
                result["customer_name"].str.contains(
                    search_name,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if search_mobile:

            result = result[
                result["mobile_number"].str.contains(
                    search_mobile,
                    na=False,
                    regex=False
                )
            ]

        if status_filter != "ALL":

            result = result[
                result["status"] == status_filter
            ]

        if type_filter != "ALL":

            result = result[
                result["transaction_type"] == type_filter
            ]

        if service_filter != "ALL":

            result = result[
                result["service_type"] == service_filter
            ]

        if min_amount > max_amount:

            st.error(
                "Minimum amount cannot be greater than maximum amount."
            )

        else:

            result = result[
                (result["amount"] >= min_amount) &
                (result["amount"] <= max_amount)
            ]

            if len(date_range) == 2:

                start_date, end_date = date_range

                dates = pd.to_datetime(
                    result["created_at"],
                    errors="coerce"
                ).dt.date

                result = result[
                    (dates >= start_date) &
                    (dates <= end_date)
                ]

            st.success(
                f"{len(result)} matching transactions found."
            )

            display_transactions(result)


# ==================================================
# 9. UPDATE TRANSACTION
# ==================================================

elif menu == "Update Transaction":

    st.title("✏️ Update Transaction")

    if df.empty:

        st.info(
            "No transactions available to update."
        )

    else:

        selected_row = st.selectbox(
            "Select Transaction",
            df["row_id"].tolist(),
            format_func=transaction_label
        )

        record = get_transaction(selected_row)

        if record:

            with st.form("update_transaction_form"):

                transaction_id = st.text_input(
                    "Transaction ID",
                    value=record[1]
                )

                customer_name = st.text_input(
                    "Customer Name",
                    value=record[2]
                )

                mobile_number = st.text_input(
                    "Mobile Number",
                    value=record[3],
                    max_chars=10
                )

                amount = st.number_input(
                    "Amount",
                    min_value=0.0,
                    value=float(record[4])
                )

                transaction_type = st.selectbox(
                    "Transaction Type",
                    TRANSACTION_TYPES,
                    index=TRANSACTION_TYPES.index(record[5])
                )

                service_type = st.selectbox(
                    "Service Type",
                    SERVICE_TYPES,
                    index=SERVICE_TYPES.index(record[6])
                )

                status = st.selectbox(
                    "Status",
                    STATUSES,
                    index=STATUSES.index(record[7])
                )

                remark = st.text_input(
                    "Remark",
                    value=record[8] or ""
                )

                update_button = st.form_submit_button(
                    "Save Changes",
                    use_container_width=True
                )

                if update_button:

                    data = get_transaction_data(
                        transaction_id,
                        customer_name,
                        mobile_number,
                        amount,
                        transaction_type,
                        service_type,
                        status,
                        remark
                    )

                    try:

                        update_transaction(
                            selected_row,
                            data
                        )

                        st.success(
                            "Transaction updated successfully!"
                        )

                        st.rerun()

                    except ValueError as error:

                        st.error(str(error))

                    except Exception as error:

                        st.error(
                            f"Unable to update transaction: {error}"
                        )


# ==================================================
# 10. DELETE AND BULK DELETE TRANSACTIONS
# ==================================================

elif menu == "Delete Transactions":

    st.title("🗑️ Delete Transactions")

    if df.empty:

        st.info(
            "No transactions available to delete."
        )

    else:

        st.subheader("Delete Individual Transaction")

        selected_delete = st.selectbox(
            "Select transaction to delete",
            df["row_id"].tolist(),
            format_func=transaction_label,
            key="single_delete"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this transaction."
        )

        if st.button("Delete Selected Transaction"):

            if confirm_delete:

                delete_transaction(selected_delete)

                st.success(
                    "Transaction deleted successfully!"
                )

                st.rerun()

            else:

                st.warning(
                    "Please confirm before deleting."
                )

        st.divider()

        st.subheader("Bulk Delete Transactions")

        selected_bulk = st.multiselect(
            "Select multiple transactions",
            df["row_id"].tolist(),
            format_func=transaction_label
        )

        confirm_bulk = st.checkbox(
            "I confirm deletion of all selected transactions."
        )

        if st.button("Delete Multiple Transactions"):

            if not selected_bulk:

                st.warning(
                    "Please select at least one transaction."
                )

            elif confirm_bulk:

                bulk_delete_transactions(selected_bulk)

                st.success(
                    f"{len(selected_bulk)} transactions deleted."
                )

                st.rerun()

            else:

                st.warning(
                    "Please confirm before deleting."
                )


# ==================================================
# 11. TRANSACTION ANALYTICS
# ==================================================

elif menu == "Transaction Analytics":

    st.title("📈 Transaction Analytics")

    if df.empty:

        st.info(
            "Add transactions to view analytics."
        )

    else:

        # ------------------------------------------
        # BASIC COUNTS
        # ------------------------------------------

        total = len(df)

        successful = df[
            df["status"] == "SUCCESS"
        ]

        failed = df[
            df["status"] == "FAILED"
        ]

        pending = df[
            df["status"] == "PENDING"
        ]

        success_count = len(successful)
        failed_count = len(failed)
        pending_count = len(pending)

        # ------------------------------------------
        # AMOUNT CALCULATIONS
        # ------------------------------------------

        total_amount = df["amount"].sum()

        success_amount = successful["amount"].sum()
        failed_amount = failed["amount"].sum()
        pending_amount = pending["amount"].sum()

        credit_amount = successful[
            successful["transaction_type"] == "CREDIT"
        ]["amount"].sum()

        debit_amount = successful[
            successful["transaction_type"] == "DEBIT"
        ]["amount"].sum()

        net_amount = credit_amount - debit_amount

        # ------------------------------------------
        # TRANSACTION STATISTICS
        # ------------------------------------------

        highest = df["amount"].max()
        lowest = df["amount"].min()
        average = df["amount"].mean()

        success_percentage = (
            success_count / total
        ) * 100

        failure_percentage = (
            failed_count / total
        ) * 100

        pending_percentage = (
            pending_count / total
        ) * 100

        # ------------------------------------------
        # TRANSACTION COUNT SUMMARY
        # ------------------------------------------

        st.subheader("Transaction Count Summary")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Transactions", total)
        col2.metric("Successful", success_count)
        col3.metric("Failed", failed_count)
        col4.metric("Pending", pending_count)

        st.divider()

        # ------------------------------------------
        # AMOUNT SUMMARY
        # ------------------------------------------

        st.subheader("Transaction Amount Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Requested Amount",
            f"₹{total_amount:,.2f}"
        )

        col2.metric(
            "Successful Amount",
            f"₹{success_amount:,.2f}"
        )

        col3.metric(
            "Failed Amount",
            f"₹{failed_amount:,.2f}"
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Pending Amount",
            f"₹{pending_amount:,.2f}"
        )

        col5.metric(
            "Successful Credit Amount",
            f"₹{credit_amount:,.2f}"
        )

        col6.metric(
            "Successful Debit Amount",
            f"₹{debit_amount:,.2f}"
        )

        st.metric(
            "Net Successful Amount (Credit - Debit)",
            f"₹{net_amount:,.2f}"
        )

        st.divider()

        # ------------------------------------------
        # HIGHEST, LOWEST AND AVERAGE
        # ------------------------------------------

        st.subheader("Transaction Statistics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Highest Transaction",
            f"₹{highest:,.2f}"
        )

        col2.metric(
            "Lowest Transaction",
            f"₹{lowest:,.2f}"
        )

        col3.metric(
            "Average Transaction",
            f"₹{average:,.2f}"
        )

        st.divider()

        # ------------------------------------------
        # TRANSACTION PERCENTAGES
        # ------------------------------------------

        st.subheader("Transaction Percentages")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Success Percentage",
            f"{success_percentage:.2f}%"
        )

        col2.metric(
            "Failure Percentage",
            f"{failure_percentage:.2f}%"
        )

        col3.metric(
            "Pending Percentage",
            f"{pending_percentage:.2f}%"
        )

        st.divider()

        # ------------------------------------------
        # STATUS-WISE SUMMARY
        # ------------------------------------------

        st.subheader("Status-wise Transaction Summary")

        status_summary = df.groupby("status").agg(
            Transaction_Count=("id", "count"),
            Total_Amount=("amount", "sum")
        ).reset_index()

        st.dataframe(
            status_summary,
            use_container_width=True,
            hide_index=True
        )

        # ------------------------------------------
        # SERVICE-WISE SUMMARY
        # ------------------------------------------

        st.subheader("Service-wise Transaction Summary")

        service_summary = df.groupby("service_type").agg(
            Transaction_Count=("id", "count"),
            Total_Amount=("amount", "sum")
        ).reset_index()

        st.dataframe(
            service_summary,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Service-wise Amount Chart")

        st.bar_chart(
            service_summary,
            x="service_type",
            y="Total_Amount"
        )

        st.divider()

        # ------------------------------------------
        # DUPLICATE TRANSACTION ID IDENTIFICATION
        # ------------------------------------------

        st.subheader(
            "Duplicate Transaction ID Identification"
        )

        duplicates = df[
            df.duplicated(
                subset=["id"],
                keep=False
            )
        ].sort_values("id")

        if duplicates.empty:

            st.success(
                "No duplicate transaction IDs found."
            )

        else:

            duplicate_count = duplicates["id"].nunique()

            st.warning(
                f"{duplicate_count} duplicate transaction IDs found."
            )

            display_transactions(duplicates)


# ==================================================
# END OF APPLICATION
# ==================================================
