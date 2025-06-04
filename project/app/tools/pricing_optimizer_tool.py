def optimize_pricing_tool(params=None, query_gemini_func=None):
    from tools.regression import optimize_pricing  # Assuming you move the code into a reusable module
    try:
        summary_df = optimize_pricing()
        return {
            "status": "success",
            "message": "📈 Pricing optimization complete.",
            "summary": summary_df.to_dict(orient="records")
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }
