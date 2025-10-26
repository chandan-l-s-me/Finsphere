import os
from typing import Dict, List


class InvestmentAdvisorAgent:
    """
    AI-powered investment advisor that recommends investment options
    based on user's savings capacity and risk profile
    """
    
    def __init__(self):
        """
        Initialize Gemini model for investment recommendations
        """
        self.use_ai = os.getenv('GEMINI_API_KEY') is not None
        
        if self.use_ai:
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                self.model = genai.GenerativeModel('models/gemini-2.5-flash')
                print("✅ Using Gemini 2.5 Flash for investment recommendations")
            except Exception as e:
                print(f"⚠️ Gemini init failed: {e}. Using rule-based recommendations.")
                self.use_ai = False
        else:
            print("ℹ️ No GEMINI_API_KEY. Using rule-based recommendations.")
    
    async def recommend_investments(self, analysis: Dict) -> Dict:
        """
        Generate personalized investment recommendations based on savings
        """
        net_savings = analysis.get('net_savings', 0)
        total_income = analysis.get('total_income', 1)
        savings_rate = analysis.get('savings_rate', 0)
        
        # Determine risk profile based on savings rate
        if savings_rate >= 30:
            risk_profile = "Aggressive"
        elif savings_rate >= 15:
            risk_profile = "Moderate"
        else:
            risk_profile = "Conservative"
        
        if self.use_ai and net_savings > 0:
            return await self._ai_recommend(net_savings, total_income, savings_rate, risk_profile)
        else:
            return self._rule_based_recommend(net_savings, total_income, savings_rate, risk_profile)
    
    async def _ai_recommend(self, net_savings: float, total_income: float, savings_rate: float, risk_profile: str) -> Dict:
        """
        Use Gemini AI to generate personalized investment recommendations
        """
        prompt = f"""
You are a financial advisor in India. Based on this financial profile, recommend specific investment options:

Financial Profile:
- Monthly Savings: ₹{net_savings:,.0f}
- Monthly Income: ₹{total_income:,.0f}
- Savings Rate: {savings_rate}%
- Risk Profile: {risk_profile}

Provide recommendations for:
1. **Health Insurance**: Specific affordable health insurance plans with coverage amounts
2. **Mutual Funds**: Top 3 specific mutual funds (growth/tax-saving) with NAV and returns
3. **Emergency Fund**: How much and where to keep it
4. **Tax-Saving Investments**: ELSS, PPF, NPS options
5. **Short-term Goals**: FD, RD, or liquid funds

For EACH recommendation, include:
- Specific product/fund name
- Expected returns or benefits
- Monthly investment amount from available savings
- Why it's suitable for this profile

Format as JSON:
{{
  "health_insurance": {{
    "recommended_plans": [
      {{
        "name": "plan name",
        "coverage": "amount",
        "premium": "monthly amount",
        "reason": "why suitable"
      }}
    ]
  }},
  "mutual_funds": {{
    "recommended_funds": [
      {{
        "name": "fund name",
        "type": "equity/debt/hybrid",
        "expected_return": "percentage",
        "monthly_sip": "amount",
        "reason": "why suitable"
      }}
    ]
  }},
  "emergency_fund": {{
    "target_amount": "amount",
    "monthly_contribution": "amount",
    "where_to_keep": "savings account/liquid fund"
  }},
  "tax_saving": {{
    "recommendations": [
      {{
        "option": "ELSS/PPF/NPS",
        "monthly_amount": "amount",
        "tax_benefit": "80C/NPS benefit",
        "reason": "why suitable"
      }}
    ]
  }},
  "allocation_strategy": {{
    "emergency_fund": "percentage",
    "mutual_funds": "percentage",
    "insurance": "percentage",
    "tax_saving": "percentage"
  }}
}}

Return ONLY valid JSON, no markdown, no extra text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            
            # Clean response
            text = response.text.strip()
            if text.startswith('```'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            
            import json
            recommendations = json.loads(text)
            
            return {
                "net_savings": float(net_savings),
                "risk_profile": risk_profile,
                "recommendations": recommendations,
                "generated_by": "Gemini 2.5 Flash",
                "disclaimer": "Investment recommendations are AI-generated and for informational purposes only. Consult a financial advisor before investing."
            }
        
        except Exception as e:
            print(f"⚠️ AI recommendation failed: {e}. Using rule-based fallback.")
            return self._rule_based_recommend(net_savings, total_income, savings_rate, risk_profile)
    
    def _rule_based_recommend(self, net_savings: float, total_income: float, savings_rate: float, risk_profile: str) -> Dict:
        """
        Rule-based investment recommendations (fallback)
        """
        recommendations = {
            "health_insurance": {
                "recommended_plans": [
                    {
                        "name": "Star Health Comprehensive",
                        "coverage": "₹5 Lakh",
                        "premium": f"₹{int(net_savings * 0.05):,}/month",
                        "reason": "Affordable comprehensive coverage suitable for your income level"
                    }
                ]
            },
            "mutual_funds": {
                "recommended_funds": []
            },
            "emergency_fund": {
                "target_amount": f"₹{int(total_income * 6):,}",
                "monthly_contribution": f"₹{int(net_savings * 0.20):,}",
                "where_to_keep": "High-interest savings account or liquid fund"
            },
            "tax_saving": {
                "recommendations": [
                    {
                        "option": "ELSS Mutual Funds",
                        "monthly_amount": f"₹{int(min(net_savings * 0.30, 12500)):,}",
                        "tax_benefit": "80C deduction up to ₹1.5 lakh",
                        "reason": "Tax savings with potential for high returns"
                    }
                ]
            },
            "allocation_strategy": {
                "emergency_fund": "20%",
                "mutual_funds": "40%",
                "insurance": "5%",
                "tax_saving": "25%",
                "discretionary": "10%"
            }
        }
        
        # Recommend mutual funds based on risk profile
        if risk_profile == "Aggressive":
            recommendations["mutual_funds"]["recommended_funds"] = [
                {
                    "name": "Axis Bluechip Fund",
                    "type": "Large Cap Equity",
                    "expected_return": "12-15%",
                    "monthly_sip": f"₹{int(net_savings * 0.25):,}",
                    "reason": "Consistent performer with good track record"
                },
                {
                    "name": "Mirae Asset Emerging Bluechip",
                    "type": "Mid Cap Equity",
                    "expected_return": "15-18%",
                    "monthly_sip": f"₹{int(net_savings * 0.15):,}",
                    "reason": "Growth-oriented for aggressive investors"
                }
            ]
        elif risk_profile == "Moderate":
            recommendations["mutual_funds"]["recommended_funds"] = [
                {
                    "name": "HDFC Balanced Advantage Fund",
                    "type": "Hybrid",
                    "expected_return": "10-12%",
                    "monthly_sip": f"₹{int(net_savings * 0.30):,}",
                    "reason": "Balanced mix of equity and debt"
                },
                {
                    "name": "ICICI Pru Equity & Debt Fund",
                    "type": "Hybrid",
                    "expected_return": "9-11%",
                    "monthly_sip": f"₹{int(net_savings * 0.10):,}",
                    "reason": "Stable returns with moderate risk"
                }
            ]
        else:  # Conservative
            recommendations["mutual_funds"]["recommended_funds"] = [
                {
                    "name": "HDFC Short Term Debt Fund",
                    "type": "Debt",
                    "expected_return": "7-8%",
                    "monthly_sip": f"₹{int(net_savings * 0.35):,}",
                    "reason": "Low risk with stable returns"
                },
                {
                    "name": "SBI Magnum Income Fund",
                    "type": "Debt",
                    "expected_return": "7-9%",
                    "monthly_sip": f"₹{int(net_savings * 0.05):,}",
                    "reason": "Conservative choice for capital preservation"
                }
            ]
        
        return {
            "net_savings": float(net_savings),
            "risk_profile": risk_profile,
            "recommendations": recommendations,
            "generated_by": "Rule-based",
            "disclaimer": "Investment recommendations are for informational purposes only. Consult a financial advisor before investing."
        }
