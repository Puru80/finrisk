# FinRisk AI Dashboard

A real-time Expected Credit Loss (ECL) analysis dashboard for a Fintech lender. This tool allows risk analysts and Chief Risk Officers (CROs) to analyze loan portfolio segments, visualize risk, and receive AI-powered recommendations.

## 🚀 Key Features

- **Real-time ECL Curve:** Interactively plots the ECL against borrower credit score segments.
- **Dynamic Segmentation:** Filter the loan book by loan purpose and home ownership status.
- **KPI Dashboard:** At-a-glance metrics for Total Loans, Exposure at Default (EAD), Probability of Default (PD), and Expected Credit Loss (ECL).
- **AI Risk Analyst:** Utilizes Google's Gemini model to provide a qualitative analysis, risk verdict, and recommended actions based on a sophisticated decision matrix.
- **Secure Login:** Role-based access for different user profiles (e.g., analyst, CRO).

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Data Manipulation:** Pandas, NumPy
- **Charting:** Plotly
- **AI Engine:** Google Gemini
- **Dependencies:** Scikit-learn

## ⚙️ Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Create and activate a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your environment variables:**
    Create a `.env` file in the root directory and add your Google Gemini API key:
    ```
    GOOGLE_API_KEY="your_gemini_api_key"
    ```

## ▶️ How to Run

Execute the following command in your terminal:

```bash
streamlit run app.py
```

Open your web browser and navigate to the local URL provided by Streamlit (usually `http://localhost:8501`).

**Login Credentials (for demo):**
- **Username:** `analyst`
- **Password:** `admin123`

## 🔗 Project Links

- **📄 Report Document:** [\[Link to Google Docs\]](https://drive.google.com/file/d/1HpJV-inYUeZjqMmzkn4I6F-9T6OoGOyv/view?usp=sharing)
- **📊 Presentation Link:** [\[Link to Google Slides\]](https://drive.google.com/file/d/1rwCjLL4XYnrIT1gxEEM7KcR7nQqAmXrv/view?usp=sharing)
- **🌐 Live Project Link:** [\[Link to Deployed App\]](https://finrisk-demo.streamlit.app/)
