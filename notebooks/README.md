# notebooks — ML model development and EDA

> **Status:** stub — built out in Phase 8.

Jupyter notebooks for one-off data exploration and the pricing model
development cycle.

## Planned notebooks

- `01_pricing_eda.ipynb` — market analysis, feature distributions, target
  inspection.
- `02_pricing_model.ipynb` — Ridge / Lasso / GradientBoosting / XGBoost /
  LightGBM with k-fold CV, RMSE comparison, SHAP value plots, MLflow runs.
- `03_register_model.ipynb` — promote the best model to MLflow's
  production stage; the FastAPI `/pricing/predict` endpoint loads from there.
