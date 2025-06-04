import pandas as pd
from pathlib import Path
import json
import time

def compute_applicant_metrics(df):
    """Compute objective metrics for each applicant."""
    results = []
    for _, row in df.iterrows():
        income = row.get("monthly_income", 0)
        rent = row.get("requested_rent", 1)
        credit_score = row.get("credit_score", 0)
        employment_status = str(row.get("employment_status", "")).lower()

        income_ratio = round(income / rent, 2) if rent > 0 else 0
        income_ok = income_ratio >= 3.0
        credit_ok = credit_score >= 650
        stable_job = "full" in employment_status or "self" in employment_status

        results.append({
            "income_to_rent_ratio": income_ratio,
            "income_3x_rent": income_ok,
            "credit_score_650_plus": credit_ok,
            "stable_employment": stable_job
        })
    
    return pd.DataFrame(results)

def call_gemini_to_rank(applicant, metrics, query_gemini_func):
    """Call Gemini to get adjusted score and summary for an applicant."""
    
    # Enhanced scoring logic that works without Gemini
    def calculate_smart_score(applicant, metrics):
        base_score = 50
        
        # Income scoring (0-30 points)
        if metrics['income_3x_rent']:
            base_score += 25
        elif metrics['income_to_rent_ratio'] >= 2.5:
            base_score += 15
        elif metrics['income_to_rent_ratio'] >= 2.0:
            base_score += 10
        
        # Credit scoring (0-25 points)
        if metrics['credit_score_650_plus']:
            base_score += 20
        
        # Employment scoring (0-15 points)
        if metrics['stable_employment']:
            base_score += 15
        
        # Rental history analysis (can add/subtract 10 points)
        rental_history = str(applicant.get('rental_history', '')).lower()
        if 'excellent' in rental_history or 'reference' in rental_history:
            base_score += 8
        elif 'no issues' in rental_history or 'always paid' in rental_history:
            base_score += 5
        elif 'evict' in rental_history:
            base_score -= 15
        elif 'late' in rental_history:
            base_score -= 5
        
        # Additional notes analysis (can add/subtract 5 points)
        notes = str(applicant.get('additional_notes', '')).lower()
        if 'non-smoker' in notes or 'no pets' in notes:
            base_score += 3
        elif 'smoker' in notes:
            base_score -= 5
        
        return max(0, min(100, base_score))
    
    # Try Gemini first, but fallback to smart scoring if it fails
    try:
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
                "{\n  \"adjusted_score\": number,\n  \"summary\": string\n}\n\n"
                f"Applicant Name: {applicant.get('full_name', 'N/A')}\n"
                f"Email: {applicant.get('email', 'N/A')}\n"
                f"Phone: {applicant.get('phone_number', 'N/A')}\n"
                f"Income-to-Rent Ratio: {metrics['income_to_rent_ratio']}\n"
                f"Meets 3x Rent Rule: {metrics['income_3x_rent']}\n"
                f"Credit Score ≥ 650: {metrics['credit_score_650_plus']}\n"
                f"Stable Employment: {metrics['stable_employment']}\n\n"
                f"Rental History: {applicant.get('rental_history', 'N/A')}\n"
                f"Additional Notes: {applicant.get('additional_notes', 'N/A')}\n"
            )
        }

        response_text = query_gemini_func([prompt])
        
        # Try to parse JSON response
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract JSON from the response
            import re
            json_match = re.search(r'\{[^}]*"adjusted_score"[^}]*\}', response_text)
            if json_match:
                return json.loads(json_match.group())
                
    except Exception as e:
        # Check if it's a quota/rate limit error
        error_msg = str(e).lower()
        is_quota_error = any(keyword in error_msg for keyword in ['quota', '429', 'rate limit', 'exceeded'])
        pass  # Fall through to smart scoring
    
    # Use enhanced fallback scoring
    smart_score = calculate_smart_score(applicant, metrics)
    
    # Generate a summary based on the scoring
    rental_history = str(applicant.get('rental_history', '')).lower()
    notes = str(applicant.get('additional_notes', '')).lower()
    
    summary_parts = []
    if metrics['income_3x_rent']:
        summary_parts.append("✅ Strong income (3x+ rent)")
    else:
        summary_parts.append("⚠️ Income below 3x rent requirement")
    
    if metrics['credit_score_650_plus']:
        summary_parts.append("✅ Good credit score")
    else:
        summary_parts.append("⚠️ Credit score below 650")
    
    if metrics['stable_employment']:
        summary_parts.append("✅ Stable employment")
    else:
        summary_parts.append("⚠️ Employment status needs review")
    
    if 'excellent' in rental_history or 'reference' in rental_history:
        summary_parts.append("✅ Excellent rental history")
    elif 'evict' in rental_history:
        summary_parts.append("❌ Previous eviction concerns")
    
    if 'non-smoker' in notes:
        summary_parts.append("✅ Non-smoker")
    
    summary = ". ".join(summary_parts) + f". Overall score: {smart_score}/100."
    
    return {
        "adjusted_score": smart_score,
        "summary": summary
    }

def evaluate_applicants(params, query_gemini_func):
    """
    Main function to evaluate and rank applicants using Gemini AI.
    """
    try:
        # Get the CSV file path
        base_dir = Path(__file__).resolve().parents[1]
        input_path = base_dir / "database" / "raw_applicants.csv"

        if not input_path.exists():
            return {
                "status": "error",
                "error": f"File not found: {input_path}",
                "message": "❌ Could not find applicant data file. Please ensure raw_applicants.csv exists in the database folder."
            }

        # Load applicant data
        df_raw = pd.read_csv(input_path)
        if df_raw.empty:
            return {
                "status": "error", 
                "error": "No data found",
                "message": "❌ No applicants to evaluate"
            }

        print(f"📊 Processing {len(df_raw)} applicants...")

        # Compute objective metrics
        df_metrics = compute_applicant_metrics(df_raw)
        
        # Evaluate each applicant with Gemini
        applicant_results = []
        for i, applicant in df_raw.iterrows():
            metrics = df_metrics.iloc[i]
            
            print(f"🔍 Evaluating: {applicant.get('full_name', 'Unknown')}")
            
            # Get Gemini's assessment
            gemini_result = call_gemini_to_rank(applicant, metrics, query_gemini_func)
            
            applicant_results.append({
                "name": applicant.get("full_name", "Unknown"),
                "email": applicant.get("email", "N/A"),
                "phone": applicant.get("phone_number", "N/A"),
                "adjusted_score": gemini_result.get("adjusted_score", 0),
                "summary": gemini_result.get("summary", "No summary available"),
                "income_ratio": metrics['income_to_rent_ratio'],
                "meets_income_req": metrics['income_3x_rent'],
                "credit_ok": metrics['credit_score_650_plus'],
                "stable_employment": metrics['stable_employment']
            })

            # Rate limiting to avoid hitting API limits
            time.sleep(0.5)

        # Sort by adjusted score
        ranked_df = pd.DataFrame(applicant_results)
        ranked_df = ranked_df.sort_values(by="adjusted_score", ascending=False).reset_index(drop=True)
        
        # Get top applicant
        top = ranked_df.iloc[0]
        
        return {
            "status": "complete",
            "message": (
                f"🏆 **Top Applicant: {top['name']}**\n"
                f"📊 **Score: {top['adjusted_score']}/100**\n"
                f"💰 Income Ratio: {top['income_ratio']}x rent\n"
                f"✅ Meets Requirements: Income({top['meets_income_req']}), Credit({top['credit_ok']}), Employment({top['stable_employment']})\n\n"
                f"📝 **Summary:** {top['summary']}"
            ),
            "ranked_applicants": ranked_df.to_dict(orient="records"),
            "total_applicants": len(ranked_df)
        }
        
    except FileNotFoundError as e:
        return {
            "status": "error",
            "error": f"File not found: {str(e)}",
            "message": "❌ Could not access applicant data file"
        }
    except pd.errors.EmptyDataError:
        return {
            "status": "error", 
            "error": "CSV file is empty or corrupted",
            "message": "❌ Applicant data file is empty or corrupted"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"Unexpected error: {str(e)}",
            "message": f"❌ Error processing applicants: {str(e)}"
        }