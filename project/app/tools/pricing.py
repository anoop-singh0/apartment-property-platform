import json

def estimate_optimal_price(base_row, comps_path):
    """
    Estimate optimal price based on similar listings in comps dataset.
    """
    if not os.path.exists(comps_path):
        return None, "Comparison dataset not found."

    if comps_path.endswith(".csv"):
        comps_df = pd.read_csv(comps_path)
    elif comps_path.endswith(".json"):
        with open(comps_path) as f:
            comps_df = pd.DataFrame(json.load(f))
    else:
        return None, "Unsupported file format."

    # Filter logic: similar location and size, +/- 1 bed/bath, within 20% sqft
    filtered = comps_df[
        (comps_df["bed"].between(base_row["bed"] - 1, base_row["bed"] + 1)) &
        (comps_df["bath"].between(base_row["bath"] - 1, base_row["bath"] + 1)) &
        (comps_df["sqft"].between(0.8 * base_row["sqft"], 1.2 * base_row["sqft"])) &
        (comps_df["city"] == base_row.get("city", ""))
    ]

    if filtered.empty:
        return None, "No comparable listings found."

    average_price = round(filtered["price"].mean())
    return average_price, None
