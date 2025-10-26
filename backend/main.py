from dotenv import load_dotenv
load_dotenv()
import pdfplumber
import re
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
from fastapi.responses import FileResponse
from agents.orchestrator import Orchestrator
from agents.memory_manager import MemoryManager
from jinja2 import Template
import pdfkit


app = FastAPI(title="FinSphere 2.0 Backend")

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize shared memory and orchestrator
memory = MemoryManager()
orchestrator = Orchestrator(memory)

def clean_amount(amt_str):
    amt_str = amt_str.strip()
    if amt_str.startswith('3') and len(amt_str) > 1:
        if amt_str[1].isdigit():
            amt_str = amt_str[1:]
    amt_str = amt_str.replace(',', '').replace('₹', '').replace('%', '').replace(' ', '')
    try:
        return float(amt_str)
    except ValueError:
        return None

def extract_phonepe_transactions_from_bytes(file_bytes: bytes):
    data = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            lines = text.split('\n')

            for line in lines:
                match = re.search(
                    r"([A-Za-z]{3}\s*\d{1,2},\s*\d{4}).*?(?:Paid to|Received from|Added to)\s+(.*?)\s+(DEBIT|CREDIT)\s+([\d,₹%\. ]+)",
                    line
                )
                if match:
                    date_str, desc, dtype, amt_raw = match.groups()
                    amt = clean_amount(amt_raw)
                    if amt is None:
                        continue
                    if dtype.upper() == "DEBIT":
                        amt = -amt
                    try:
                        date = datetime.strptime(date_str.strip(), "%b %d,%Y").strftime("%d-%m-%Y")
                    except ValueError:
                        date = date_str.strip()
                    data.append([date, amt, desc.strip()])

    if data:
        return pd.DataFrame(data, columns=["Date", "Amount", "Description"])
    else:
        return None


@app.get("/")
def read_root():
    return {"message": "FinSphere 2.0 API - Ready"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload CSV or PDF containing financial transactions.
    - If CSV → parsed directly
    - If PDF → extracted using regex
    """
    try:
        contents = await file.read()

        # Detect file type by extension
        filename = file.filename.lower()
        if filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(contents.decode('utf-8')))

        elif filename.endswith('.pdf'):
            df = extract_phonepe_transactions_from_bytes(contents)
            if df is None or df.empty:
                raise HTTPException(status_code=400, detail="No transactions found in PDF.")

        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Upload a CSV or PDF.")

        # Clean and validate
        df = df.dropna(subset=['Amount'])
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
        df = df.dropna(subset=['Amount'])

        memory.store_data('raw_transactions', df)

        return {
            "status": "success",
            "file_type": "PDF" if filename.endswith('.pdf') else "CSV",
            "message": f"Uploaded {len(df)} transactions successfully",
            "preview": df.head(5).to_dict('records')
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")

@app.post("/analyze")
async def analyze_finances():
    """
    Run complete financial analysis using agent orchestrator
    """
    try:
        # Check if data exists
        if not memory.has_data('raw_transactions'):
            raise HTTPException(status_code=400, detail="No data uploaded. Please upload CSV first.")
        
        # Orchestrator runs all agents
        result = await orchestrator.run_analysis()
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/insights")
async def get_insights():
    """
    Get AI-generated financial insights
    """
    try:
        insights = memory.get_data('insights')
        if not insights:
            raise HTTPException(status_code=404, detail="No insights available. Run /analyze first.")
        
        return insights
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching insights: {str(e)}")

@app.get("/credit-score")
async def get_credit_score():
    """
    Get blockchain-ready FairScore
    """
    try:
        credit_data = memory.get_data('credit_score')
        if not credit_data:
            raise HTTPException(status_code=404, detail="No credit score available. Run /analyze first.")
        
        return credit_data
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching credit score: {str(e)}")

@app.get("/investment-recommendations")
async def get_investment_recommendations():
    """
    Get AI-generated investment recommendations (mutual funds, insurance, etc.)
    """
    try:
        investment_data = memory.get_data('investment_recommendations')
        if not investment_data:
            raise HTTPException(status_code=404, detail="No investment recommendations available. Run /analyze first.")
        
        return investment_data
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching investment recommendations: {str(e)}")

@app.get("/dashboard")
async def get_dashboard():
    """
    Get complete dashboard data (all agent outputs combined)
    """
    try:
        return {
            "analysis": memory.get_data('analysis'),
            "insights": memory.get_data('insights'),
            "credit_score": memory.get_data('credit_score'),
            "investment_recommendations": memory.get_data('investment_recommendations'),
            "timestamp": memory.get_data('last_updated')
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard: {str(e)}")

@app.delete("/reset")
async def reset_data():
    """
    Clear all stored data (useful for testing)
    """
    memory.clear()
    return {"status": "success", "message": "All data cleared"}


@app.get("/download-report")
async def download_report():
    dashboard = {
        "analysis": memory.get_data('analysis') or {},
        "insights": memory.get_data('insights') or {},
        "credit_score": memory.get_data('credit_score') or {},
        "investment_recommendations": memory.get_data('investment_recommendations') or {},
        "timestamp": memory.get_data('last_updated')
    }
    template_str = """
    <html>
    <head>
      <style>
        body { font-family: Arial; }
        .header { font-size: 24px; font-weight: bold; }
        .section { margin: 20px 0;}
      </style>
    </head>
    <body>
      <div class="header">FinSphere Financial Report</div>
      <div class="section">
        <h3>Summary</h3>
        <p>Total Income: {{ analysis.total_income }}</p>
        <p>Total Expenses: {{ analysis.total_expenses }}</p>
        <p>Net Savings: {{ analysis.net_savings }}</p>
        <p>Savings Rate: {{ analysis.savings_rate }}%</p>
      </div>
      <div class="section">
        <h3>FairScore</h3>
        <p>Score: <b>{{ credit_score.fair_score }}</b> ({{ credit_score.rating }})</p>
        {% if credit_score.achievements %}
        <ul>
          {% for ach in credit_score.achievements %}
          <li>{{ ach }}</li>
          {% endfor %}
        </ul>
        {% endif %}
      </div>
      <div class="section">
        <h3>AI Insights</h3>
        {% if insights and insights.insights %}
        <ul>
          {% for insight in insights.insights %}
          <li>{{ insight }}</li>
          {% endfor %}
        </ul>
        <p>Generated by: {{ insights.generated_by }}</p>
        {% else %}
        <p>No AI insights generated.</p>
        {% endif %}
      </div>
      <div class="section">
        <h3>Investment Recommendations</h3>
        {% if investment_recommendations and investment_recommendations.net_savings %}
        <p>Net Savings: {{ investment_recommendations.net_savings }}</p>
        {% endif %}
        {% if investment_recommendations and investment_recommendations.risk_profile %}
        <p>Risk Profile: {{ investment_recommendations.risk_profile }}</p>
        {% endif %}
        {% if (not investment_recommendations) or ((not investment_recommendations.net_savings) and (not investment_recommendations.risk_profile)) %}
        <p>No recommendations available.</p>
        {% endif %}
      </div>
    </body>
    </html>
    """
    html = Template(template_str).render(**dashboard)
    pdf_path = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"   # <--- update the path for your system!
    config = pdfkit.configuration(wkhtmltopdf=pdf_path)
    pdfkit.from_string(html, "report.pdf", configuration=config)
    return FileResponse("report.pdf", media_type="application/pdf", filename="FinSphere_Report.pdf")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting FinSphere 2.0...")
    uvicorn.run(app, host="0.0.0.0", port=8001)
