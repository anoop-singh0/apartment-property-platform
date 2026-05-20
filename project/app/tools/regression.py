import pandas as pd
import numpy as np
import re
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import warnings
from sklearn.linear_model import LinearRegression
from sklearn.linear_model import Ridge

warnings.filterwarnings('ignore')

def logistic_price_optimizer(uploaded_file, query_gemini_func):
    try:
        web_data = pd.read_csv("project/app/database/webscraped_apartment_data.csv")
        target_data = pd.read_csv(uploaded_file)
    except Exception as e:
        return {"status": "error", "error": f"File loading failed: {str(e)}"}

    # === Clean price ===
    web_data['price'] = web_data['price'].astype(str).str.replace('$', '').str.replace(',', '')
    web_data['price'] = web_data['price'].str.extract(r'(\d+)').astype(float)

    for col in ['beds', 'baths', 'sqft']:
        if col in web_data.columns:
            web_data[col] = web_data[col].astype(str).apply(
                lambda x: np.mean([float(n) for n in re.findall(r'\d+', x)]) if re.findall(r'\d+', x) else np.nan
            )

    web_data = web_data.dropna(subset=['price'])

    # --- Remove outliers from training data ---
    lower = web_data['price'].quantile(0.05)
    upper = web_data['price'].quantile(0.95)
    web_data = web_data[(web_data['price'] >= lower) & (web_data['price'] <= upper)]

    # --- Log-transform price and sqft ---
    web_data['log_price'] = np.log(web_data['price'])
    if 'sqft' in web_data.columns:
        web_data['log_sqft'] = np.log(web_data['sqft'].clip(lower=1))

    # === Prepare target data ===
    df = target_data.copy()
    # --- Auto-rename columns to match training features ---
    rename_map = {
        'bed': 'beds', 'bedroom': 'beds', 'bedrooms': 'beds',
        'bath': 'baths', 'bathroom': 'baths', 'bathrooms': 'baths',
        'area': 'sqft', 'sq. ft.': 'sqft', 'square_feet': 'sqft', 'square feet': 'sqft',
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    # -----------------------------------------------------
    for col in ['beds', 'baths', 'sqft']:
        if col not in df.columns:
            df[col] = 0
    # Clip sqft to training range
    if 'sqft' in df.columns:
        min_sqft = web_data['sqft'].min()
        max_sqft = web_data['sqft'].max()
        df['sqft'] = df['sqft'].clip(lower=min_sqft, upper=max_sqft)
        df['log_sqft'] = np.log(df['sqft'].clip(lower=1))

    # --- Find shared numeric features ---
    exclude_cols = set(['id', 'name', 'rent', 'price', 'optimal_price', 'opportunity_cost', 'vacant', 'features', 'features_list'])
    web_numeric = set(web_data.select_dtypes(include=[np.number]).columns) - set(['log_price'])
    df_numeric = set(df.select_dtypes(include=[np.number]).columns)
    shared = list((web_numeric & df_numeric) - exclude_cols)
    # If 'sqft' is present, use 'log_sqft' instead
    feature_cols = []
    for col in shared:
        if col == 'sqft' and 'log_sqft' in web_data.columns and 'log_sqft' in df.columns:
            feature_cols.append('log_sqft')
        elif col != 'sqft':
            feature_cols.append(col)
    feature_cols = sorted(set(feature_cols))

    # Train regression model on shared features
    X = web_data[feature_cols].fillna(0)
    y = web_data['log_price']
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = Ridge(alpha=5.0)
    model.fit(X_scaled, y)

    # Prepare prediction data
    for col in feature_cols:
        if col not in df.columns:
            df[col] = 0
    X_target = df[feature_cols].fillna(0)
    X_target = X_target.reindex(columns=X.columns, fill_value=0)
    X_target_scaled = scaler.transform(X_target)

    # Predict log-rent, then exponentiate
    df['optimal_price'] = np.exp(model.predict(X_target_scaled)).round(2)
    # === Compute opportunity cost ===
    opportunity_cost = []
    for _, row in df.iterrows():
        rent = row.get('rent', 0)
        if pd.notna(rent):
            cost = row['optimal_price'] - rent
        else:
            cost = row['optimal_price']
        opportunity_cost.append(round(cost, 2))

    df['opportunity_cost'] = opportunity_cost

    # === Revenue Summary ===
    current_revenue = df[df['vacant'].str.lower() == 'no']['rent'].sum()
    predicted_revenue = df[df['vacant'].str.lower() == 'no']['optimal_price'].sum()
    revenue_gain = predicted_revenue - current_revenue

    # === Table to Display ===
    table_cols = ['id', 'name'] + feature_cols + ['rent', 'optimal_price', 'opportunity_cost']
    table_cols = [col for col in table_cols if col in df.columns]
    table = df[table_cols].round(2)

    # === Gemini Summary ===
    summary_msg = [
        {"role": "user", "content": f"Pricing optimization is projected to increase rental revenue by ${revenue_gain:,.2f}. Write a brief summary for a property manager."}
    ]
    summary = query_gemini_func(summary_msg)

    print("Training data feature means:")
    print(X.mean())
    print("Uploaded data feature means:")
    print(X_target.mean())
    print("Training data feature stds:")
    print(X.std())
    print("Uploaded data feature stds:")
    print(X_target.std())

    return {
        "status": "success",
        "summary": summary.strip(),
        "preview_table": table,
        "revenue_gain": revenue_gain
    }
