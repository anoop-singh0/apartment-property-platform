import pandas as pd
import json
import time

# === Step 1: Compute Objective Metrics ===
def compute_applicant_metrics(df):
    """
    Computes:
    - income_to_rent_ratio (float)
    - income_3x_rent (bool)
    - credit_score_650_plus (bool)
    - stable_employment (bool)
    """
    def evaluate_row(row):
        income = row.get("monthly_income", 0)
        rent = row.get("requested_rent", 1)
        credit_score = row.get("credit_score", 0)
        employment_status = str(row.get("employment_status", "")).lower()

        income_ratio = round(income / rent, 2)
        income_ok = income_ratio >= 3.0
        credit_ok = credit_score >= 650
        stable_job = "full" in employment_status or "self" in employment_status

        return pd.Series({
            "income_to_rent_ratio": income_ratio,
            "income_3x_rent": income_ok,
            "credit_score_650_plus": credit_ok,
            "stable_employment": stable_job
        })

    return df.apply(evaluate_row, axis=1)

# === Step 2: Gemini API Call ===
def call_gemini_to_rank(applicant, metrics, query_gemini_func):
    """
    Sends applicant data + metrics to Gemini for score adjustment and summary.
    """

    prompt = {
        "role": "system",
        "content": (
            "You are an AI assistant helping evaluate rental applicants. Each applicant has already been "
            "objectively scored based on income-to-rent ratio, credit score, and employment status. Your task is to:\n\n"
            "1. Adjust the score based on the applicant's rental history and additional notes.\n"
            "2. Penalize evictions, smoking, and frequent moves.\n"
            "3. Reward pet-free applicants, clean history, or landlord references.\n"
            "4. Return a refined score between 0–100 and a short summary explaining the decision.\n\n"
            "Respond in JSON format ONLY:\n"
            "{\n"
            "  \"adjusted_score\": number,\n"
            "  \"summary\": string\n"
            "}\n\n"
            f"Applicant Name: {applicant['full_name']}\n"
            f"Email: {applicant['email']}\n"
            f"Phone: {applicant['phone_number']}\n"
            f"Income-to-Rent Ratio: {metrics['income_to_rent_ratio']}\n"
            f"Meets 3x Rent Rule: {metrics['income_3x_rent']}\n"
            f"Credit Score ≥ 650: {metrics['credit_score_650_plus']}\n"
            f"Stable Employment: {metrics['stable_employment']}\n\n"
            f"Rental History: {applicant['rental_history']}\n"
            f"Additional Notes: {applicant['additional_notes']}\n"
        )
    }

    try:
        response_text = query_gemini_func([prompt])
        return json.loads(response_text)
    except Exception as e:
        return {
            "adjusted_score": None,
            "summary": f"Error calling Gemini: {e}"
        }

# === Step 3: Ranking Logic ===
def rank_applicants(df_raw, query_gemini_func):
    """
    Loops over all applicants, computes metrics, calls Gemini for each,
    and returns a DataFrame with scores and summaries.
    """
    df_metrics = compute_applicant_metrics(df_raw)
    applicant_results = []

    for i, applicant in df_raw.iterrows():
        metrics = df_metrics.iloc[i]
        result = call_gemini_to_rank(applicant, metrics, query_gemini_func)

        applicant_results.append({
            "name": applicant["full_name"],
            "email": applicant["email"],
            "phone": applicant["phone_number"],
            "adjusted_score": result.get("adjusted_score"),
            "summary": result.get("summary")
        })

        time.sleep(1)  # Optional: rate limit protection

    return pd.DataFrame(applicant_results).sort_values(by="adjusted_score", ascending=False).reset_index(drop=True)

# === Optional: Mock Gemini Function for Testing ===
def mock_query_gemini_func(messages):
    """
    Simulates Gemini API by returning a dummy score and summary based on basic heuristics.
    """
    content = messages[0]["content"].lower()
    score = 60
    if "evict" in content:
        score -= 20
    if "smok" in content:
        score -= 10
    if "pet" not in content:
        score += 5
    if "excellent history" in content:
        score += 10

    score = max(0, min(100, score))  # clamp to [0, 100]

    return json.dumps({
        "adjusted_score": score,
        "summary": "Score adjusted based on rental history and notes. No eviction, no pets."
    })

# === Main Entry Point ===
if __name__ == "__main__":
    input_path = "database/raw_applicants.csv"  # ✅ Updated path
    df_raw = pd.read_csv(input_path)

    results_df = rank_applicants(df_raw, query_gemini_func=mock_query_gemini_func)

    print("\nTop Ranked Applicants:\n")
    print(results_df.head(10).to_string(index=False))
