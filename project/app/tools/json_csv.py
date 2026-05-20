import json
import csv
import pandas as pd
from typing import List, Dict, Any

def flatten_floor_plans(floor_plans: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Flatten floor plans into individual rows with property info."""
    flattened = []
    for plan in floor_plans:
        flat_plan = {
            'floor_plan_name': plan.get('name', ''),
            'price': plan.get('price', ''),
            'beds': plan.get('beds', ''),
            'baths': plan.get('baths', ''),
            'sqft': plan.get('sqft', ''),
            'features': '|'.join(plan.get('features', []))
        }
        flattened.append(flat_plan)
    return flattened

def flatten_amenities(amenities: Dict[str, List[str]]) -> str:
    """Convert amenities dictionary to pipe-separated string."""
    return '|'.join([f"{k}:{','.join(v)}" for k, v in amenities.items()])

def json_to_csv():
    # Read JSON file
    with open('apartments_listings_detailed.json', 'r') as f:
        listings = json.load(f)
    
    # Prepare data for CSV
    rows = []
    for listing in listings:
        property_info = listing['details']['propertyInfo']
        base_info = {
            'property_name': property_info.get('name', ''),
            'address': property_info.get('address', ''),
            'phone': property_info.get('phone', ''),
            'description': property_info.get('description', ''),
            'amenities': flatten_amenities(listing['details'].get('amenities', {}))
        }
        
        # Create a row for each floor plan
        floor_plans = flatten_floor_plans(listing['details'].get('floorPlans', []))
        for plan in floor_plans:
            row = {**base_info, **plan}
            rows.append(row)
    
    # Convert to DataFrame for easier handling
    df = pd.DataFrame(rows)
    
    # Reorder columns for better readability
    column_order = [
        'property_name',
        'address',
        'phone',
        'floor_plan_name',
        'price',
        'beds',
        'baths',
        'sqft',
        'features',
        'amenities',
        'description'
    ]
    df = df[column_order]
    
    # Save to CSV
    df.to_csv('apartments_listings.csv', index=False)
    print(f"Successfully converted JSON to CSV. Total rows: {len(df)}")

if __name__ == "__main__":
    json_to_csv()

