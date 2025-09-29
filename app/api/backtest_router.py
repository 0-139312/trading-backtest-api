from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json
from typing import List

from app.schemas.backtest import BacktestRunRequest, BacktestRunResponse, Backtest
from app.schemas.result import BacktestResultResponse, MetricResult, TradeResult

from app.models.backtest import Backtest as BacktestModel
from app.models.metric import Metric as MetricModel
from app.models.trade import Trade as TradeModel

from app.core.database import SessionLocal
from app.services.backtester import run_backtest_logic


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


router = APIRouter(
    prefix="/backtests",
    tags=["Backtests"]
)


@router.post("/run", response_model=BacktestRunResponse)
def run_backtest(request: BacktestRunRequest, db: Session = Depends(get_db)):
    """
    Dispara a execução de um novo backtest.
    """
    print(f"Recebida requisição para rodar backtest: {request.model_dump_json(indent=2)}")


    new_backtest = BacktestModel(
        ticker=request.ticker,
        start_date=request.start_date,
        end_date=request.end_date,
        strategy_type=request.strategy_type,
        strategy_params_json=json.dumps(request.strategy_params) if request.strategy_params else "{}",
        initial_cash=request.initial_cash,
        commission=request.commission,
        status="PENDING"
    )
    db.add(new_backtest)
    db.commit()
    db.refresh(new_backtest)

    print(f"Backtest registrado no banco com ID: {new_backtest.id}")

    
    run_backtest_logic(db=db, backtest_id=new_backtest.id)

 
    db.refresh(new_backtest)

  
    return BacktestRunResponse(
        backtest_id=new_backtest.id,
        status=new_backtest.status,
        message="Backtest execution finished."
    )


@router.get("/{backtest_id}/results", response_model=BacktestResultResponse)
def get_backtest_results(backtest_id: int, db: Session = Depends(get_db)):
    """
    Retorna os resultados detalhados de um backtest específico.
    """
   
    metrics = db.query(MetricModel).filter(MetricModel.backtest_id == backtest_id).first()
    if not metrics:
        raise HTTPException(status_code=404, detail="Resultados não encontrados para o backtest ID fornecido.")
    
 
    trades = db.query(TradeModel).filter(TradeModel.backtest_id == backtest_id).order_by(TradeModel.date).all()
    
    return BacktestResultResponse(
        backtest_id=backtest_id,
        metrics=MetricResult.model_validate(metrics), 
        trades=[TradeResult.model_validate(trade) for trade in trades]  
    )


@router.get("/", response_model=List[Backtest])
def list_backtests(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """
    Lista os backtests executados com paginação.
    """
    backtests = db.query(BacktestModel).order_by(BacktestModel.created_at.desc()).offset(skip).limit(limit).all()
    return backtests