from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Optional, Dict, Any

class BacktestRunRequest(BaseModel):
    ticker: str
    start_date: date
    end_date: date
    strategy_type: str
    strategy_params: Optional[Dict[str, Any]] = None
    initial_cash: float = 100000.0
    commission: float = 0.001

class BacktestRunResponse(BaseModel):
    backtest_id: int
    status: str
    message: str

class Backtest(BaseModel):
    model_config = ConfigDict(from_attributes=True) 

    id: int
    created_at: datetime
    ticker: str
    start_date: date
    end_date: date
    strategy_type: str
    strategy_params_json: Optional[str] = None
    initial_cash: float
    commission: float
    status: str