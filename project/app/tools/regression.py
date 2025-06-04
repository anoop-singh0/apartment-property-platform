# import pandas as pd
# import numpy as np
# from sklearn.model_selection import train_test_split
# from sklearn.linear_model import LinearRegression
# from sklearn.preprocessing import StandardScaler
# from sklearn.metrics import mean_squared_error, r2_score
# import warnings
# import re
# warnings.filterwarnings('ignore')

# def optimize_pricing():
#     # Load the datasets
#     try:
#         web_scraped_data = pd.read_csv('project/app/database/webscraped_apartment_data.csv')
#         our_apartments = pd.read_csv('project/app/database/apartments.csv')
#     except FileNotFoundError as e:
#         print(f"Error: Could not find required CSV file - {e}")
#         return None

#     # Clean and prepare web scraped data
#     web_scraped_data['price'] = web_scraped_data['price'].str.replace('$', '').str.replace(',', '')
#     web_scraped_data['price'] = web_scraped_data['price'].str.extract('(\d+)').astype(float)
    
#     # Handle range values in numeric columns by taking the average
#     for col in ['beds', 'baths', 'sqft']:
#         if col in web_scraped_data.columns:
#             web_scraped_data[col] = web_scraped_data[col].astype(str).apply(
#                 lambda x: np.mean([float(num) for num in re.findall(r'\d+', x)]) if re.findall(r'\d+', x) else np.nan
#             )
#         else:
#             print(f"Warning: Column '{col}' not found in web_scraped_data")

#     # Drop rows where price is NaN
#     web_scraped_data = web_scraped_data.dropna(subset=['price'])

#     # Prepare features for training
#     feature_columns = [col for col in ['beds', 'baths', 'sqft'] if col in web_scraped_data.columns]
    
#     # Create dummy variables for amenities
#     if 'amenities' in web_scraped_data.columns:
#         web_scraped_data['amenities'] = web_scraped_data['amenities'].astype(str)
#         web_scraped_data['amenities_list'] = web_scraped_data['amenities'].str.split(',')
#         amenity_dummies = pd.get_dummies(web_scraped_data['amenities_list'].apply(pd.Series).stack()).groupby(level=0).sum()
#         web_scraped_data = pd.concat([web_scraped_data, amenity_dummies], axis=1)
#         feature_columns.extend(amenity_dummies.columns)

#     # Prepare training data
#     X = web_scraped_data[feature_columns].copy()
#     y = web_scraped_data['price']  # Using 'price' as target column

#     # Handle missing values
#     X = X.fillna(X.mean())
    
#     # Scale the features
#     scaler = StandardScaler()
#     X_scaled = scaler.fit_transform(X)

#     # Remove rows where price is NaN
#     X = X[~y.isna()]
#     y = y[~y.isna()]

#     # Split the data
#     X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

#     # Train the model
#     model = LinearRegression()
#     model.fit(X_train, y_train)

#     # Evaluate the model
#     y_pred = model.predict(X_test)
#     mse = mean_squared_error(y_test, y_pred)
#     r2 = r2_score(y_test, y_pred)
    
#     print(f"Model Performance:")
#     print(f"Mean Squared Error: {mse:.2f}")
#     print(f"R² Score: {r2:.2f}")

#     # Prepare vacant apartments for prediction
#     vacant_apartments = our_apartments[our_apartments['vacant'] == 'yes'].copy()
    
#     # Create amenity dummies for vacant apartments
#     if 'features' in vacant_apartments.columns:
#         vacant_apartments['features'] = vacant_apartments['features'].astype(str)
#         vacant_apartments['features_list'] = vacant_apartments['features'].str.split(';')
#         vacant_feature_dummies = pd.get_dummies(vacant_apartments['features_list'].apply(pd.Series).stack()).groupby(level=0).sum()
#         vacant_apartments = pd.concat([vacant_apartments, vacant_feature_dummies], axis=1)
        
#         # Ensure all amenity columns from training exist in vacant apartments
#         for col in amenity_dummies.columns:
#             if col not in vacant_apartments.columns:
#                 vacant_apartments[col] = 0

#     # Ensure all feature columns exist in vacant_apartments
#     for col in feature_columns:
#         if col not in vacant_apartments.columns:
#             vacant_apartments[col] = np.nan  # or 0, depending on your preference

#     # Prepare features for prediction
#     X_vacant = vacant_apartments[feature_columns].copy()
#     X_vacant = X_vacant.fillna(X_vacant.mean())
#     X_vacant = X_vacant.fillna(0)
#     X_vacant_scaled = scaler.transform(X_vacant)

#     # Predict prices
#     predicted_prices = model.predict(X_vacant_scaled)
    
#     # Calculate opportunity cost and adjust prices
#     opportunity_cost = vacant_apartments['opportunity_cost'].fillna(0)
#     predicted_prices = predicted_prices + opportunity_cost
    
#     # Update vacant apartments with predicted prices
#     vacant_apartments['predicted_rent'] = predicted_prices.round(2)
    
#     # Create a summary of predictions
#     predictions_summary = vacant_apartments[['id', 'name', 'bed', 'bath', 'sqft', 'predicted_rent', 'opportunity_cost']].copy()
#     predictions_summary = predictions_summary.sort_values('predicted_rent', ascending=False)
    
#     print("\nPredicted Rental Prices for Vacant Apartments:")
#     print(predictions_summary.to_string(index=False))
    
#     # Update the original apartments dataframe with predicted prices
#     mask = our_apartments['vacant'] == 'yes'
#     our_apartments.loc[mask, 'rent'] = pd.Series(predicted_prices.round(2), index=vacant_apartments.index)
    
#     # Calculate opportunity cost based on vacancy status
#     mask_vacant = our_apartments['vacant'] == 'yes'
#     mask_occupied = our_apartments['vacant'] == 'no'
    
#     # Calculate opportunity costs for vacant and occupied units
#     vacant_opportunity_cost = predicted_prices.round(2)  # For vacant units, opportunity cost is the predicted price
#     occupied_opportunity_cost = (predicted_prices[mask_occupied] - our_apartments.loc[mask_occupied, 'rent']).round(2)  # For occupied units, opportunity cost is predicted - current rent
    
#     # Update opportunity costs in the dataframe
#     our_apartments.loc[mask_vacant, 'opportunity_cost'] = vacant_opportunity_cost
#     our_apartments.loc[mask_occupied, 'opportunity_cost'] = occupied_opportunity_cost


#     # Save updated apartments data
#     our_apartments.to_csv('project/app/database/apartments.csv', index=False)
#     print("\nUpdated apartment prices have been saved to project/app/database/apartments.csv")
    
#     return predictions_summary

# if __name__ == "__main__":
#     optimize_pricing()




import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import warnings
import re

warnings.filterwarnings('ignore')

def optimize_pricing():
    # Load the datasets
    try:
        web_scraped_data = pd.read_csv('project/app/database/webscraped_apartment_data.csv')
        our_apartments = pd.read_csv('project/app/database/apartments.csv')
    except FileNotFoundError as e:
        print(f"Error: Could not find required CSV file - {e}")
        return None

    # Clean and prepare web scraped data
    web_scraped_data['price'] = web_scraped_data['price'].str.replace('$', '').str.replace(',', '')
    #web_scraped_data['price'] = web_scraped_data['price'].str.extract('(\d+)').astype(float)
    web_scraped_data['price'] = web_scraped_data['price'].str.extract(r'(\d+)').astype(float)

    # Handle range values
    for col in ['beds', 'baths', 'sqft']:
        if col in web_scraped_data.columns:
            web_scraped_data[col] = web_scraped_data[col].astype(str).apply(
                lambda x: np.mean([float(num) for num in re.findall(r'\d+', x)]) if re.findall(r'\d+', x) else np.nan
            )

    web_scraped_data.dropna(subset=['price'], inplace=True)

    # Feature engineering
    feature_columns = [col for col in ['beds', 'baths', 'sqft'] if col in web_scraped_data.columns]

    if 'amenities' in web_scraped_data.columns:
        web_scraped_data['amenities'] = web_scraped_data['amenities'].astype(str)
        web_scraped_data['amenities_list'] = web_scraped_data['amenities'].str.split(',')
        amenity_dummies = pd.get_dummies(web_scraped_data['amenities_list'].apply(pd.Series).stack()).groupby(level=0).sum()
        web_scraped_data = pd.concat([web_scraped_data, amenity_dummies], axis=1)
        feature_columns.extend(amenity_dummies.columns)

    X = web_scraped_data[feature_columns].fillna(0)
    y = web_scraped_data['price']

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

    model = LinearRegression()
    model.fit(X_train, y_train)

    # Predict for our apartments
    target_df = our_apartments.copy()

    if 'features' in target_df.columns:
        target_df['features'] = target_df['features'].astype(str)
        target_df['features_list'] = target_df['features'].str.split(';')
        feature_dummies = pd.get_dummies(target_df['features_list'].apply(pd.Series).stack()).groupby(level=0).sum()
        target_df = pd.concat([target_df, feature_dummies], axis=1)
        for col in amenity_dummies.columns:
            if col not in target_df.columns:
                target_df[col] = 0

    for col in feature_columns:
        if col not in target_df.columns:
            target_df[col] = 0

    X_target = target_df[feature_columns].fillna(0)
    X_target_scaled = scaler.transform(X_target)
    predicted_rent = model.predict(X_target_scaled).round(2)

    # Assign optimal rent
    our_apartments['optimal_rent'] = predicted_rent

    # Compute opportunity cost
    opportunity_cost = []

    for idx, row in our_apartments.iterrows():
        if str(row['vacant']).lower() == 'yes':
            opportunity_cost.append(row['optimal_rent'])  # lost income
        elif str(row['vacant']).lower() == 'no':
            try:
                rent = float(row['rent'])
                cost = row['optimal_rent'] - rent
            except:
                cost = row['optimal_rent']
            opportunity_cost.append(round(cost, 2))
        else:
            opportunity_cost.append(np.nan)

    our_apartments['opportunity_cost'] = opportunity_cost

    # Save updated dataset
    our_apartments.to_csv('project/app/database/apartments.csv', index=False)

    # Return preview table
    preview = our_apartments[['id', 'name', 'bed', 'bath', 'sqft', 'rent', 'optimal_rent', 'opportunity_cost']]
    preview = preview.sort_values('optimal_rent', ascending=False).round(2)

    print("🔧 Pricing optimization complete. Updated CSV.")
    return preview
