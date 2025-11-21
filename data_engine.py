import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import roc_auc_score
import pickle

# 1. Load Data
df = pd.read_csv("loan_data.csv")

# 2. Data Cleaning & Preprocessing
# Drop rows with missing critical values or impute
df["person_emp_exp"] = df["person_emp_exp"].fillna(df["person_emp_exp"].median())
df["loan_int_rate"] = df["loan_int_rate"].fillna(df["loan_int_rate"].median())

# Remove outliers (e.g., age > 100)
df = df[df["person_age"] < 100]

# 3. Feature Engineering for PD Model
# Define features
numeric_features = [
    "person_age",
    "person_income",
    "person_emp_exp",
    "loan_amnt",
    "loan_int_rate",
    "loan_percent_income",
    "cb_person_cred_hist_length",
]
categorical_features = [
    "person_home_ownership",
    "loan_intent",
    "previous_loan_defaults_on_file",
]

# Pipeline for processing
preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)

# 4. Train PD Model (Logistic Regression)
# Target: loan_status (1 is Default)
X = df.drop("loan_status", axis=1)
y = df["loan_status"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Create pipeline with Probability calibration implied by LogReg
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000)),
    ]
)

print("Training PD Model...")
model.fit(X_train, y_train)

# Validate
train_auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
print(f"Model Trained. Validation AUC: {train_auc:.2f}")

# 5. Calculate Risk Metrics for the WHOLE dataset
print("Calculating Risk Metrics...")

# PD (Probability of Default)
df["PD"] = model.predict_proba(X)[:, 1]

# EAD (Exposure at Default) - Assuming full loan amount is at risk
df["EAD"] = df["loan_amnt"]

# LGD (Loss Given Default) - Heuristic based on Home Ownership
# Renters have higher LGD (80%), Owners have lower (40%)
lgd_map = {"RENT": 0.80, "MORTGAGE": 0.50, "OWN": 0.40, "OTHER": 0.75}
df["LGD"] = df["person_home_ownership"].map(lgd_map).fillna(0.75)

# ECL (Expected Credit Loss)
df["ECL"] = df["PD"] * df["LGD"] * df["EAD"]

# 6. Segmentation for the CRO
# We create a 'Risk_Tier' based on PD
df["Risk_Tier"] = pd.qcut(
    df["PD"], q=5, labels=["Very Low", "Low", "Medium", "High", "Very High"]
)

# 7. Save for the Application
df.to_csv("processed_loan_data.csv", index=False)
# Save the model for future inference if needed
with open("pd_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Success! 'processed_loan_data.csv' created with ECL columns.")