from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import List, Optional

class TradeResult(BaseModel):
   
    model_config = ConfigDict(from_attributes=True)

    date: date
    side: str
    price: float
    size: float
    commission: float
    pnl: float

class MetricResult(BaseModel):
  
    model_config = ConfigDict(from_attributes=True)
    
    total_return_pct: Optional[float] = 0.0
    sharpe_ratio: Optional[float] = 0.0
    max_drawdown_pct: Optional[float] = 0.0

class BacktestResultResponse(BaseModel):
    backtest_id: int
    metrics: MetricResult
    trades: List[TradeResult]
 