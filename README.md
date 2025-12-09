# 🎯 Campaign Budget Allocator — ROI Optimization Agent

A production-style Python project that builds an **intelligent marketing budget allocation agent**.  
The system analyzes historical campaign performance, computes ROI metrics, injects industry benchmarks, and performs **mathematical optimization** to recommend the best spend distribution across channels.

This repository includes:

- ✅ A fully modular Python **Budget Allocation Agent**
- ✅ **Diminishing-returns optimization model (a·xᵇ)**
- ✅ FastAPI backend for real-time recommendations
- ✅ Streamlit dashboard for interactive visualization
- ✅ Jupyter notebook for exploration
- ✅ Automated ETL pipeline for dataset cleaning
- ✅ PyTest unit tests
- ✅ Professional project structure

---

## 🚀 Features

### **1. Intelligent Budget Allocation Agent**
- ROI computation  
- Conversions per dollar  
- Revenue estimation  
- Linear and diminishing-returns optimization  

### **2. Complete Optimization Engine**
Supports:
- Linear optimization  
- Diminishing returns model  
- Budget constraints  
- Channel-wise min/max limits  

### **3. FastAPI Backend**
Expose recommendations via:
POST /recommend
GET /health

markdown
Copy code

### **4. Streamlit Dashboard**
Interactive visual tool to:
- Upload datasets  
- View campaign metrics  
- Run optimization  
- Download allocations  

### **5. Data Cleaning Pipeline**
Convert raw marketing exports into a standardized format:
date, channel, spend, impressions, clicks, conversions, revenue

yaml
Copy code

### **6. Notebook Analysis**
`notebooks/campaign_agent_demo.ipynb`  
Demonstrates metrics, plots, and model outputs.

---

## 🏗 Project Structure

AI Task/
│
├── data/
│ ├── marketing_campaign_dataset.csv
│ ├── cleaned_marketing_history.csv
│
├── notebooks/
│ └── campaign_agent_demo.ipynb
│
├── src/
│ ├── agent.py
│ ├── optimizer.py
│ ├── data_loader.py
│ ├── benchmarks.py
│ ├── utils.py
│ ├── api.py # FastAPI service
│ └── app.py # Streamlit UI
│
├── test/
│ └── test_agent.py
│
├── run_agent.py
├── prepare_data.py
├── requirements.txt
└── README.md

yaml
Copy code

---

## 🧠 Optimization Logic

### **Objective**
Maximize total expected conversions:

\[
\max \sum a_i \cdot x_i^b
\]

Where:
- `xᵢ` = spend
- `a` and `b` learned from historical data

### **Constraints**
- Total spend ≤ budget  
- Per-channel min/max limits  
- No negative allocation  

Two modes:

| Mode | Description |
|------|-------------|
| `linear` | Simple proportional to conversion per dollar |
| `diminishing` | Uses a·xᵇ model (more realistic) |

---

## 🧪 Example Model Output

For **$10,000** budget:

Allocation:
Email: $1,666.67
Facebook: $1,666.67
Google Ads:$1,666.67
Instagram: $1,666.67
Website: $1,666.67
YouTube: $1,666.67

Total Expected Conversions: 11.86
Expected Revenue: $2.08M

yaml
Copy code

---

## 🛠 Installation

### 1️⃣ Install dependencies
```bash
pip install -r requirements.txt
🧹 2️⃣ Prepare Dataset (ETL)
bash
Copy code
python src/prepare_data.py --input data/marketing_campaign_dataset.csv --output data/cleaned_marketing_history.csv
🤖 3️⃣ Run Agent Directly
bash
Copy code
python run_agent.py
📊 4️⃣ Run Streamlit Dashboard
bash
Copy code
streamlit run src/app.py
🔌 5️⃣ Run FastAPI Backend
bash
Copy code
python -m uvicorn src.api:app --reload
Test in browser:

arduino
Copy code
http://127.0.0.1:8000/docs
📓 6️⃣ Run Jupyter Notebook
bash
Copy code
jupyter notebook
Open:

bash
Copy code
notebooks/campaign_agent_demo.ipynb
🧪 7️⃣ Run Tests
bash
Copy code
pytest -q
🧰 Technologies Used
Component	Tool
Backend	FastAPI
Dashboard	Streamlit
Optimization	SciPy
Data Processing	Pandas, NumPy
Notebook	Jupyter
Testing	PyTest

⭐ Summary
This project demonstrates:

End-to-end data engineering

ETL + modeling + optimization

API + UI integration

Realistic marketing science agent

Production-style architecture

Perfect for showcasing AI/ML + Backend Engineering skills.

arduino
Copy code
© 2025 — Campaign Budget Allocator (AI Task)