# tools/contract_generator_tool.py
import os
from datetime import datetime
from fpdf import FPDF

# def generate_rental_contract(params, query_gemini_func=None):
#     required_fields = ["tenant_name", "landlord_name", "address", "start_date", "end_date", "rent", "security_deposit"]
#     missing = [f for f in required_fields if not params.get(f)]
#     if missing:
#         return {"status": "error", "error": f"Missing fields: {', '.join(missing)}"}

#     # Fill in the contract
#     contract = f"""
# # 📝 Rental Agreement

# This Agreement is made on **{datetime.now().strftime('%B %d, %Y')}** between **{params['landlord_name']}** ("Landlord") and **{params['tenant_name']}** ("Tenant").

# Landlord agrees to rent to Tenant the dwelling located at **{params['address']}** under the following terms:

# ## 1. Lease Term

# This is a fixed-term lease starting on **{params['start_date']}** and ending on **{params['end_date']}**.

# ## 2. Rent

# The monthly rent shall be **${params['rent']}**, due on the 1st of each month.

# ## 3. Security Deposit

# A security deposit of **${params['security_deposit']}** will be paid by Tenant prior to move-in.

# ...

# [continue with other clauses from your template]

# ---

# **Signed by Tenant:** _______________________  
# **Date:** ___________________

# **Signed by Landlord:** _____________________  
# **Date:** ___________________
# """

#     # Optional: Use Gemini to rewrite in legal style
#     if query_gemini_func:
#         try:
#             response = query_gemini_func([
#                 {"role": "user", "content": f"Polish and finalize this rental contract:\n\n{contract}"}
#             ], max_tokens=1800)
#             return {"status": "success", "markdown": response.strip()}
#         except Exception as e:
#             return {"status": "error", "error": f"Gemini error: {str(e)}"}

#     return {"status": "success", "markdown": contract}


def generate_contract_pdf(params, query_gemini_func):
    required_fields = ["tenant_name", "landlord_name", "property_address", "unit", "start_date", "end_date", "rent", "security_deposit"]
    missing = [f for f in required_fields if not params.get(f)]
    if missing:
        return {"status": "error", "error": f"Missing fields: {', '.join(missing)}"}

    # Construct Gemini prompt
    prompt = f"""
Write a legally formatted residential rental agreement with the following details:

- Tenant Name: {params['tenant_name']}
- Landlord Name: {params['landlord_name']}
- Property Address: {params['property_address']}
- Unit: {params['unit']}
- Start Date: {params['start_date']}
- End Date: {params['end_date']}
- Monthly Rent: ${params['rent']}
- Security Deposit: ${params['security_deposit']}

Include standard clauses for: lease term, rent, security deposit, maintenance, utilities, pets, subletting, termination, governing law, and signatures. The contract should be formal, professional, and output in well-structured markdown. Replace [brackets] with the actual values and just output the contract only and no other text
"""

    markdown = query_gemini_func([{"role": "user", "content": prompt}])

    # Write to PDF
    pdf_path = os.path.join("contracts", f"{params['tenant_name'].replace(' ', '_')}_contract.pdf")
    os.makedirs("contracts", exist_ok=True)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in markdown.splitlines():
        pdf.multi_cell(0, 10, line.strip())
    pdf.output(pdf_path)

    return {
        "status": "success",
        "message": markdown,  # the full contract text
        "pdf_path": pdf_path
    }

