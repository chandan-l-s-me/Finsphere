from typing import Any, Dict, Optional
import json
from datetime import datetime

class MemoryManager:
    """
    Shared memory store for all agent outputs
    In production, replace with Redis or PostgreSQL
    """
    
    def __init__(self):
        self.memory: Dict[str, Any] = {}
    
    def store_data(self, key: str, value: Any):
        """Store data with timestamp"""
        self.memory[key] = {
            "data": value,
            "timestamp": datetime.now().isoformat()
        }
        print(f"📦 Memory: Stored '{key}'")
    
    def get_data(self, key: str) -> Optional[Any]:
        """Retrieve data"""
        if key in self.memory:
            return self.memory[key]["data"]
        return None
    
    def has_data(self, key: str) -> bool:
        """Check if key exists"""
        return key in self.memory
    
    def clear(self):
        """Clear all memory"""
        self.memory = {}
        print("🗑️ Memory: Cleared all data")
    
    def get_all(self) -> Dict:
        """Get all stored data"""
        return {k: v["data"] for k, v in self.memory.items()}
    
    def export_json(self) -> str:
        """Export memory as JSON (useful for debugging)"""
        return json.dumps(self.get_all(), indent=2, default=str)
