
import sqlite3
from datetime import datetime


# ==================================================
# 1. DATABASE CONFIGURATION
# ==================================================

DATABASE_NAME = "transactions.db"

TRANSACTION_TYPES = [
    "CREDIT",
    "DEBIT"
]

SERVICE_TYPES = [
    "UPI",
    "DMT",
    "AEPS",
    "BBPS"
]

STATUSES = [
    "SUCCESS",
    "FAILED",
    "PENDING"
]


# ==================================================
# 2. DATABASE CONNECTION
# ==================================================

def get_connection():

    conn = sqlite3.connect(DATABASE_NAME)

    return conn


# ==================================================
# 3. INITIALIZE DATABASE
# ==================================================

def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transaction_management (

                row_id INTEGER PRIMARY KEY AUTOINCREMENT,

                id TEXT NOT NULL,

                customer_name TEXT NOT NULL,

                mobile_number TEXT NOT NULL,

                amount REAL NOT NULL,

                transaction_type TEXT NOT NULL,

                service_type TEXT NOT NULL,

                status TEXT NOT NULL,

                remark TEXT,

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL

            )
        """)

        conn.commit()


# ==================================================
# 4. INPUT VALIDATION
# ==================================================

def validate_transaction(data):

    transaction_id = str(
        data.get("id", "")
    ).strip()

    customer_name = str(
        data.get("customer_name", "")
    ).strip()

    mobile_number = str(
        data.get("mobile_number", "")
    ).strip()

    transaction_type = str(
        data.get("transaction_type", "")
    ).strip().upper()

    service_type = str(
        data.get("service_type", "")
    ).strip().upper()

    status = str(
        data.get("status", "")
    ).strip().upper()

    remark = str(
        data.get("remark", "")
    ).strip()

    try:

        amount = float(data.get("amount"))

    except (TypeError, ValueError):

        raise ValueError(
            "Please enter a valid transaction amount."
        )

    if not transaction_id:

        raise ValueError(
            "Transaction ID is required."
        )

    if not customer_name:

        raise ValueError(
            "Customer name is required."
        )

    if not mobile_number.isdigit() or len(mobile_number) != 10:

        raise ValueError(
            "Mobile number must contain exactly 10 digits."
        )

    if amount < 0:

        raise ValueError(
            "Transaction amount cannot be negative."
        )

    if transaction_type not in TRANSACTION_TYPES:

        raise ValueError(
            "Invalid transaction type."
        )

    if service_type not in SERVICE_TYPES:

        raise ValueError(
            "Invalid service type."
        )

    if status not in STATUSES:

        raise ValueError(
            "Invalid transaction status."
        )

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


# ==================================================
# 5. ADD TRANSACTION
# ==================================================

def add_transaction(data):

    data = validate_transaction(data)

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO transaction_management (

                id,
                customer_name,
                mobile_number,
                amount,
                transaction_type,
                service_type,
                status,
                remark,
                created_at,
                updated_at

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,

            (
                data["id"],
                data["customer_name"],
                data["mobile_number"],
                data["amount"],
                data["transaction_type"],
                data["service_type"],
                data["status"],
                data["remark"],
                current_time,
                current_time
            )
        )

        conn.commit()


# ==================================================
# 6. GET ALL TRANSACTIONS
# ==================================================

def get_all_transactions():

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT
                row_id,
                id,
                customer_name,
                mobile_number,
                amount,
                transaction_type,
                service_type,
                status,
                remark,
                created_at,
                updated_at

            FROM transaction_management

            ORDER BY row_id DESC
            """
        )

        records = cursor.fetchall()

    return records


# ==================================================
# 7. GET SINGLE TRANSACTION
# ==================================================

def get_transaction(row_id):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT
                row_id,
                id,
                customer_name,
                mobile_number,
                amount,
                transaction_type,
                service_type,
                status,
                remark,
                created_at,
                updated_at

            FROM transaction_management

            WHERE row_id = ?
            """,

            (row_id,)
        )

        record = cursor.fetchone()

    return record


# ==================================================
# 8. UPDATE TRANSACTION
# ==================================================

def update_transaction(row_id, data):

    data = validate_transaction(data)

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as conn:

        cursor = conn.execute(
            """
            UPDATE transaction_management

            SET

                id = ?,
                customer_name = ?,
                mobile_number = ?,
                amount = ?,
                transaction_type = ?,
                service_type = ?,
                status = ?,
                remark = ?,
                updated_at = ?

            WHERE row_id = ?
            """,

            (
                data["id"],
                data["customer_name"],
                data["mobile_number"],
                data["amount"],
                data["transaction_type"],
                data["service_type"],
                data["status"],
                data["remark"],
                current_time,
                row_id
            )
        )

        if cursor.rowcount == 0:

            raise ValueError(
                "Transaction not found."
            )

        conn.commit()


# ==================================================
# 9. DELETE SINGLE TRANSACTION
# ==================================================

def delete_transaction(row_id):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            DELETE FROM transaction_management

            WHERE row_id = ?
            """,

            (row_id,)
        )

        if cursor.rowcount == 0:

            raise ValueError(
                "Transaction not found."
            )

        conn.commit()


# ==================================================
# 10. BULK DELETE TRANSACTIONS
# ==================================================

def bulk_delete_transactions(row_ids):

    if not row_ids:

        return

    placeholders = ",".join(
        "?" for _ in row_ids
    )

    with get_connection() as conn:

        conn.execute(
            f"""
            DELETE FROM transaction_management

            WHERE row_id IN ({placeholders})
            """,

            tuple(row_ids)
        )

        conn.commit()


# ==================================================
# 11. DUPLICATE TRANSACTION ID IDENTIFICATION
# ==================================================

def get_duplicate_transactions():

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT *
            FROM transaction_management

            WHERE id IN (

                SELECT id

                FROM transaction_management

                GROUP BY id

                HAVING COUNT(*) > 1

            )

            ORDER BY id
            """
        )

        records = cursor.fetchall()

    return records


# ==================================================
# END OF DATABASE MODULE
# ==================================================
