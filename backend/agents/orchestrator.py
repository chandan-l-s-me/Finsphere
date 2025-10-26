"""
FinSphere 2.0 - Agent Orchestrator
Coordinates all financial analysis agents
"""

from agents.analysis_agent import AnalysisAgent
from agents.insights_agent import InsightsAgent
from agents.credit_agent import CreditAgent
from agents.investment_advisor_agent import InvestmentAdvisorAgent
from agents.memory_manager import MemoryManager


class Orchestrator:
    """
    Coordinates all agents to produce complete financial analysis
    Manages workflow: Analysis → Insights → Credit → Investment Recommendations
    """
    
    def __init__(self, memory: MemoryManager):
        """
        Initialize all agents
        """
        self.memory = memory
        self.analysis_agent = AnalysisAgent()
        self.insights_agent = InsightsAgent()
        self.credit_agent = CreditAgent()
        self.investment_advisor = InvestmentAdvisorAgent()
    
    async def run_analysis(self):
        """
        Coordinate all 5 agents to produce complete analysis
        
        Workflow:
        1. Analysis Agent - Calculate financial metrics & categorize expenses
        2. Insights Agent - Generate AI-powered insights
        3. Credit Agent - Calculate FairScore
        4. Investment Advisor - Recommend investment options
        5. Store all results in memory
        """
        print(" Orchestrator: Starting analysis pipeline...")
        
        # Get raw data from memory
        df = self.memory.get_data('raw_transactions')
        
        if df is None:
            raise ValueError("No data found in memory. Please upload CSV first.")
        
        # ═══════════════════════════════════════════════════════════════
        # AGENT 1: Analysis Agent
        # ═══════════════════════════════════════════════════════════════
        print(" Running Analysis Agent...")
        analysis_result = await self.analysis_agent.analyze(df)
        self.memory.store_data('analysis', analysis_result)
        
        # ═══════════════════════════════════════════════════════════════
        # AGENT 2: Insights Agent
        # ═══════════════════════════════════════════════════════════════
        print(" Running Insights Agent...")
        insights_result = await self.insights_agent.generate_insights(df, analysis_result)
        self.memory.store_data('insights', insights_result)
        
        # ═══════════════════════════════════════════════════════════════
        # AGENT 3: Credit Agent
        # ═══════════════════════════════════════════════════════════════
        print(" Running Credit Agent...")
        credit_result = await self.credit_agent.calculate_score(df, analysis_result)
        self.memory.store_data('credit_score', credit_result)
        
        # ═══════════════════════════════════════════════════════════════
        # AGENT 4: Investment Advisor Agent
        # ═══════════════════════════════════════════════════════════════
        print(" Running Investment Advisor Agent...")
        investment_result = await self.investment_advisor.recommend_investments(analysis_result)
        self.memory.store_data('investment_recommendations', investment_result)
        
        # ═══════════════════════════════════════════════════════════════
        # Store metadata
        # ═══════════════════════════════════════════════════════════════
        from datetime import datetime
        self.memory.store_data('last_updated', datetime.now().isoformat())
        
        print(" Orchestrator: Analysis complete!")
        
        # Return aggregated results
        return {
            "status": "success",
            "analysis": analysis_result,
            "insights": insights_result,
            "credit_score": credit_result,
            "investment_recommendations": investment_result,
            "timestamp": datetime.now().isoformat()
        }
