import pandas as pd

df = pd.read_csv("loan_data.csv")

LGD = 0.45

df["credit_score_range"] = pd.cut(
    df["credit_score"],
    bins=[300, 580, 670, 740, 800, 850],
    labels=["Poor", "Fair", "Good", "Very Good", "Excellent"],
)

summary = (
    df.groupby("credit_score_range")
    .agg(
        number_of_rows=("loan_status", "count"),
        average_PD=("loan_status", "mean"),
        total_EAD=("loan_amnt", "sum"), 
        average_loan=("loan_amnt", "mean"),
    )
    .reset_index()
)

summary["ECL"] = summary["total_EAD"] * summary["average_PD"] * LGD

print(summary)
