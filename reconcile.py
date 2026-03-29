"""
reconcile.py
------------
Automated reconciliation script for synthetic finance data.
Simulates Record-to-Report (R2R) reconciliations by matching journal entries
against invoices and payments, flagging mismatches and calculating cycle times.
"""

import pandas as pd
from tabulate import tabulate

# Step 1: Load synthetic datasets
journal_entries = pd.read_csv("data/journal_entries.csv")
invoices = pd.read_csv("data/invoices.csv")
payments = pd.read_csv("data/payments.csv")

# Step 2: Basic reconciliation logic
# Match journal entries with invoices and payments by transaction ID
reconciled = journal_entries.merge(invoices, on="transaction_id", how="left") \
                            .merge(payments, on="transaction_id", how="left")

# Step 3: Flag mismatches
# Example: if invoice amount != payment amount, mark as exception
reconciled["exception_flag"] = reconciled.apply(
    lambda row: "Mismatch" if row["invoice_amount"] != row["payment_amount"] else "OK",
    axis=1
)

# Step 4: Calculate cycle time (days between invoice date and payment date)
reconciled["cycle_time_days"] = (
    pd.to_datetime(reconciled["payment_date"]) - pd.to_datetime(reconciled["invoice_date"])
).dt.days

# Step 5: Print summary results
summary = reconciled.groupby("exception_flag").size().reset_index(name="count")
print("\nReconciliation Summary:")
print(tabulate(summary, headers="keys", tablefmt="psql"))

print("\nSample Records:")
print(tabulate(reconciled.head(10), headers="keys", tablefmt="psql"))

# Step 6: Export results for BI visualization
reconciled.to_csv("data/reconciled_output.csv", index=False)
print("\nReconciled data exported to data/reconciled_output.csv")
