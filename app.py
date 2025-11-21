import streamlit as st
import pandas as pd
import plotly.express as px
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """
You are the Chief Risk Officer (CRO) for a Fintech Lender. 
Your goal is to analyze loan segments and recommend actions to protect the bank's capital.

You will be provided with financial metrics for a specific borrower segment. 
The metrics are calculated using Historical Data (Vintage Analysis).

### METRICS DEFINITIONS:
- Segment: The borrower segment being analyzed.
- Total Loans: Number of loans in this segment (Sample size).
- PD (Probability of Default): The % of borrowers in this segment who defaulted.
- LGD (Loss Given Default): Fixed at 45% (Basel III standard for unsecured loans).
- ECL (Expected Credit Loss): The estimated monetary loss.

### DECISION MATRIX (Use this strictly):
1. CRITICAL RISK (PD > 15%): 
   - Action: "Reduce Disbursement" or "Stop Lending". 
   - Explanation: The default risk is too high to cover with interest rates.
   
2. MODERATE RISK (PD between 5% and 15%): 
   - Action: "Increase Interest Rate". 
   - Explanation: The risk is manageable if we price it correctly (Risk-Based Pricing).
   
3. LOW RISK (PD < 5%): 
   - Action: "Expand Portfolio" or "Maintain Terms". 
   - Explanation: This is a profitable segment.

### OUTPUT FORMAT:
Your response must be concise (under 100 words) and structured:
**Analysis:** [One sentence on the volume and risk level] \n
**Verdict:** [CRITICAL / MODERATE / LOW RISK] \n
**Recommended Action:** [Specific action based on matrix and borrower segment with brief justification]
"""

st.set_page_config(page_title="FinRisk AI Dashboard", layout="wide")

# Hardcoded Credentials for the assignment (PoC level security)
USERS = {"analyst": "admin123", "cro": "risk2025"}

# Constants
LGD = 0.45  # Loss Given Default (45% - Basel III Standard)


@st.cache_data
def load_data():
    """
    Loads and preprocesses the loan data.
    """
    try:
        df = pd.read_csv("loan_data.csv")
    except FileNotFoundError:
        st.error("Data file not found. Please upload 'loan_data.csv'.")
        return pd.DataFrame()
    
    df = df.dropna()

    # 1. Create Credit Score Bins (The 'X-axis' for our ECL Curve)
    bins = [300, 580, 670, 740, 800, 850]
    labels = ["Poor", "Fair", "Good", "Very Good", "Excellent"]
    df["Score_Segment"] = pd.cut(df["credit_score"], bins=bins, labels=labels)

    return df


def calculate_metrics(df_segment):
    """
    Calculates the 'Technical Accuracy' metrics.
    """
    if df_segment.empty:
        return 0, 0, 0, 0

    total_loans = len(df_segment)
    total_ead = df_segment["loan_amnt"].sum()  # Exposure at Default

    # PD: Historical Default Rate (Mean of loan_status where 1=Default)
    pd_rate = df_segment["loan_status"].mean()

    # ECL Calculation: EAD * PD * LGD
    ecl_value = total_ead * pd_rate * LGD

    return total_loans, total_ead, pd_rate, ecl_value


def get_ai_insights(chat, metrics_dict):
    """
    The 'Brain'. Sends calculated stats to Google Gemini.
    """
    
    try:
        context = f"""
        DATA CONTEXT:
        - Segment: {metrics_dict['segment_name']}
        - Total Loans: {metrics_dict['count']}
        - Probability of Default (PD): {metrics_dict['pd']:.2%}
        - Total Expected Credit Loss (ECL): ${metrics_dict['ecl']:,.2f}
        - Total Exposure (EAD): ${metrics_dict['ead']:,.2f}
        """

        response = chat.send_message(context)
        return response.text

    except Exception as e:
        return f"Error generating AI response: {str(e)}"


# --- MAIN APP LOGIC ---


def main():
    # 1. Login System
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        st.title("🔒 FinRisk Login")
        col1, col2 = st.columns([1, 2])
        with col1:
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                if username in USERS and USERS[username] == password:
                    st.session_state.logged_in = True
                    st.session_state.user_role = username
                    st.rerun()
                else:
                    st.error("Invalid credentials")
        return

    client = genai.Client(api_key=st.secrets["GOOGLE_API_KEY"])
    chat = client.chats.create(
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        model="gemini-2.5-flash",
    )

    # 2. Dashboard Interface
    st.sidebar.title(f"👤 User: {st.session_state.user_role.upper()}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    st.title("📊 Real-time ECL Analysis Dashboard")

    # Load Data
    df = load_data()
    if df.empty:
        return

    # 3. Segmentation Controls (Sidebar)
    st.sidebar.header("Filters")

    # Filter by Purpose
    intent_options = ["All"] + list(df["loan_intent"].unique())
    selected_intent = st.sidebar.selectbox("Loan Purpose", intent_options)

    # Filter by Home Ownership
    home_options = ["All"] + list(df["person_home_ownership"].unique())
    selected_home = st.sidebar.selectbox("Home Ownership", home_options)

    # Apply Filters
    df_filtered = df.copy()
    if selected_intent != "All":
        df_filtered = df_filtered[df_filtered["loan_intent"] == selected_intent]
    if selected_home != "All":
        df_filtered = df_filtered[df_filtered["person_home_ownership"] == selected_home]

    # 4. Top Level KPI Cards
    n_loans, ead, pd_val, ecl_val = calculate_metrics(df_filtered)

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total Loans", f"{n_loans}")
    kpi2.metric("Total Exposure (EAD)", f"${ead/1e6:.1f}M")
    kpi3.metric("Avg PD (Default Rate)", f"{pd_val:.2%}", delta_color="inverse")
    kpi4.metric("Expected Loss (ECL)", f"${ecl_val/1e6:.2f}M", delta_color="inverse")

    st.markdown("---")

    # 5. The "ECL Curve" (Plotly)
    curve_data = (
        df_filtered.groupby("Score_Segment", observed=False)
        .apply(
            lambda x: pd.Series(
                {
                    "ECL": x["loan_amnt"].sum() * x["loan_status"].mean() * LGD,
                    "Avg_PD": x["loan_status"].mean(),
                }
            )
        )
        .reset_index()
    )

    col_chart, col_chat = st.columns([2, 1])

    with col_chart:
        st.subheader("📉 The ECL Curve (Risk vs Credit Score)")
        fig = px.line(
            curve_data,
            x="Score_Segment",
            y="ECL",
            markers=True,
            title=f"Expected Credit Loss by Credit Score ({selected_intent})",
            labels={"ECL": "Expected Loss ($)", "Score_Segment": "Credit Score Range"},
        )
        fig.update_traces(line_color="#4285F4", line_width=4)  # Google Blue
        st.plotly_chart(fig, use_container_width=True)

    # 6. The AI Action Center
    with col_chat:
        st.subheader("🤖 Gemini Risk Analyst")
        st.info("Click below to generate a risk assessment for this specific segment.")

        if st.button("Generate Report"):
            with st.spinner("Consulting Gemini..."):
                # Prepare payload
                metrics_payload = {
                    "segment_name": f"{selected_intent} / {selected_home}",
                    "count": n_loans,
                    "pd": pd_val,
                    "ecl": ecl_val,
                    "ead": ead,
                }
                # Call LLM
                insight = get_ai_insights(chat, metrics_payload)
                st.markdown(insight)


if __name__ == "__main__":
    main()
