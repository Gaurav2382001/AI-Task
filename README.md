Project Architecture
                           +-----------------------+
                           |  Cleaned Marketing    |
                           |       Dataset         |
                           +-----------+-----------+
                                       |
                            Data Loader / ETL
                                       |
                                       v
                      +------------------------------+
                      |     ROI & Performance        |
                      |     Metric Computation       |
                      +------------------------------+
                                       |
                                       v
                      +------------------------------+
                      |     Benchmark Injection      |
                      | (Industry Typical Values)    |
                      +------------------------------+
                                       |
                                       v
                      +------------------------------------------+
                      |         Optimization Engine              |
                      |   • Linear allocation                    |
                      |   • Diminishing returns (a * x^b)        |
                      |   • Budget constraints                   |
                      +------------------+-----------------------+
                                       |
                                       v
                    +---------------------------------------+
                    | Budget Allocation Agent               |
                    | Returns:                              |
                    |   - allocation per channel            |
                    |   - expected conversions              |
                    |   - expected revenue                  |
                    +------------------+--------------------+
                                       |
                     +-----------------+----------------------+
                     |                                        |
                     v                                        v
         +-----------------------+              +----------------------------+
         |      Streamlit UI     |              |         FastAPI API        |
         | Interactive Dashboard |              | POST /recommend            |
         +-----------------------+              +----------------------------+
Project Structure
AI Task/
├── data/
│   ├── marketing_campaign_dataset.csv
│   ├── cleaned_marketing_history.csv
├── notebooks/
│   └── campaign_agent_demo.ipynb
├── src/
│   ├── agent.py
│   ├── data_loader.py
│   ├── optimizer.py
│   ├── utils.py
│   ├── benchmarks.py
│   ├── api.py
│   └── app.py (Streamlit)
├── run_agent.py
├── requirements.txt
└── README.md
Optimization Logic
maximize   Σ conversions(channel)
subject to Σ spend(channel) = total_budget
           spend(channel) ≥ min
           spend(channel) ≤ max

POST /recommend
Request:
{
  "budget": 10000,
  "mode": "diminishing"
}
How to Run
jupyter notebook

Streamlit App
streamlit run src/app.py

FastAPI Server
python -m uvicorn src.api:app --reload

Run Agent Directly
python run_agent.py

Results

Example model output (for $10,000 budget):
Channel Allocation:
Email:     $1,666.67
Facebook:  $1,666.67
Google Ads:$1,666.67
Instagram: $1,666.67
Website:   $1,666.67
YouTube:   $1,666.67

Total Expected Conversions: 11.86
Expected Revenue: $2.08M
