from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from .models import SalesInput, SalesOutput
from .ml_model import load_or_train_model, get_metrics
import pandas as pd
import numpy as np
import os

app = FastAPI(
    title="Walmart Sales Prediction API",
    description="Predicción de ventas semanales con Random Forest y validación temporal",
    version="2.0.0"
)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Cargar modelo al iniciar
MODEL_NAME = "RandomForest"
model, scaler, metrics = load_or_train_model(model_name=MODEL_NAME)

FEATURES = [
    "Store_Avg_Sales",
    "Store_Size_Tier_Enc",
    "Week",
    "Month",
    "Year",
    "Is_EndOfYear",
    "Holiday_Flag",
    "Temperature",
    "CPI",
    "Unemployment"
]
SCALE_COLS = ["Temperature", "CPI", "Unemployment", "Store_Avg_Sales"]

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
def health():
    return {"status": "OK", "model_loaded": True, "model_name": metrics.get("model", "Unknown")}

@app.get("/metrics")
def get_model_metrics():
    return get_metrics()

@app.post("/predict", response_model=SalesOutput)
def predict(data: SalesInput):
    try:
        input_df = pd.DataFrame([data.dict()])[FEATURES]
        input_df[SCALE_COLS] = scaler.transform(input_df[SCALE_COLS])
        log_pred = model.predict(input_df)[0]
        
        # Validar que log_pred no sea extremadamente grande
        if log_pred > 30:  # log(ventas) > 30 es un valor irreal (ventas > 1e13 USD)
            log_pred = 30.0
        elif log_pred < 10:  # valor mínimo razonable
            log_pred = 10.0
            
        weekly_sales = np.expm1(log_pred)
        return SalesOutput(log_Weekly_Sales=log_pred, Weekly_Sales=weekly_sales)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
@app.post("/retrain")
def retrain_model(
    model_name: str = Query("RandomForest", description="Modelo a entrenar"),
    use_grid_search: bool = Query(False, description="Realizar búsqueda de hiperparámetros")
):
    global model, scaler, metrics
    try:
        grid_params = None
        if use_grid_search and model_name == "RandomForest":
            grid_params = {
                'n_estimators': [50, 100, 200],
                'max_depth': [10, 20, None],
                'min_samples_split': [2, 5, 10]
            }
        elif use_grid_search and model_name == "GradientBoosting":
            grid_params = {
                'n_estimators': [50, 100],
                'learning_rate': [0.05, 0.1],
                'max_depth': [3, 5]
            }
        model, scaler, metrics = load_or_train_model(
            model_name=model_name,
            force_retrain=True,
            use_grid_search=use_grid_search,
            grid_params=grid_params
        )
        return {"message": f"Modelo {model_name} reentrenado exitosamente", "metrics": metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)