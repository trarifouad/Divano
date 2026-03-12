import httpx
import json
from typing import Optional, Any, Dict, List


class APIClient:
    """Helper class to interact with the FastAPI backend"""

    BASE_URL = "http://127.0.0.1:8000/api/v1"

    @staticmethod
    def get(endpoint: str, params: Optional[Dict] = None) -> Any:
        try:
            with httpx.Client(base_url=APIClient.BASE_URL) as client:
                response = client.get(endpoint, params=params)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"❌ API GET Error ({endpoint}): {e}")
            return None

    @staticmethod
    def post(endpoint: str, data: Dict) -> Any:
        try:
            with httpx.Client(base_url=APIClient.BASE_URL) as client:
                response = client.post(endpoint, json=data)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"❌ API POST Error ({endpoint}): {e}")
            return None

    @staticmethod
    def check_health() -> bool:
        result = APIClient.get("/health")
        return result is not None and result.get("status") == "healthy"
