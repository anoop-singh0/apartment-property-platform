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


# def generate_contract_pdf(params, query_gemini_func):
#     required_fields = ["tenant_name", "landlord_name", "property_address", "unit", "start_date", "end_date", "rent", "security_deposit"]
#     missing = [f for f in required_fields if not params.get(f)]
#     if missing:
#         return {"status": "error", "error": f"Missing fields: {', '.join(missing)}"}

#     # Construct Gemini prompt
#     prompt = f"""
# Write a legally formatted residential rental agreement with the following details:

# - Tenant Name: {params['tenant_name']}
# - Landlord Name: {params['landlord_name']}
# - Property Address: {params['property_address']}
# - Unit: {params['unit']}
# - Start Date: {params['start_date']}
# - End Date: {params['end_date']}
# - Monthly Rent: ${params['rent']}
# - Security Deposit: ${params['security_deposit']}

# Include full standard clauses for: lease term, rent, security deposit, maintenance, utilities, pets, subletting, termination, governing law, and signatures. The contract should be formal, professional, and output in well-structured markdown. Replace [brackets] with the actual values and just output the contract only and no other text. When you put save the contract in a pdf, dont put it into markdown format, have it formatted properly with the correct spacing and formatting.
# """

#     markdown = query_gemini_func([{"role": "user", "content": prompt}])

#     # Write to PDF
#     pdf_path = os.path.join("contracts", f"{params['tenant_name'].replace(' ', '_')}_contract.pdf")
#     os.makedirs("contracts", exist_ok=True)

#     pdf = FPDF()
#     pdf.add_page()
#     pdf.set_font("Arial", size=12)
#     for line in markdown.splitlines():
#         pdf.multi_cell(0, 10, line.strip())
#     pdf.output(pdf_path)

#     return {
#         "status": "success",
#         "message": markdown,  # the full contract text
#         "pdf_path": pdf_path
#     }


# from fpdf import FPDF
# from io import BytesIO

# def generate_contract_pdf(params, query_gemini_func):
#     required_fields = ["tenant_name", "landlord_name", "property_address", "unit", "start_date", "end_date", "rent", "security_deposit"]
#     missing = [f for f in required_fields if not params.get(f)]
#     if missing:
#         return {"status": "error", "error": f"Missing fields: {', '.join(missing)}"}

#     # Construct Gemini prompt
#     prompt = f"""
# Write a legally formatted residential rental agreement with the following details:

# - Tenant Name: {params['tenant_name']}
# - Landlord Name: {params['landlord_name']}
# - Property Address: {params['property_address']}
# - Unit: {params['unit']}
# - Start Date: {params['start_date']}
# - End Date: {params['end_date']}
# - Monthly Rent: ${params['rent']}
# - Security Deposit: ${params['security_deposit']}

# Include full standard clauses for: lease term, rent, security deposit, maintenance, utilities, pets, subletting, termination, governing law, and signatures. The contract should be formal, professional, and output in well-structured markdown. Replace [brackets] with the actual values and just output the contract only and no other text. When you put save the contract in a pdf, dont put it into markdown format, have it formatted properly with the correct spacing and formatting.
# """

#     markdown = query_gemini_func([{"role": "user", "content": prompt}])

#     # Generate PDF in memory
#     pdf = FPDF()
#     pdf.add_page()
#     pdf.set_auto_page_break(auto=True, margin=15)
#     pdf.set_font("Times", size=12)

#     for line in markdown.splitlines():
#         pdf.multi_cell(0, 10, line.strip())

#     pdf_buffer = BytesIO()
#     pdf.output(pdf_buffer)
#     pdf_buffer.seek(0)

#     return {
#         "status": "success",
#         "message": markdown,   # if you still want to show the text
#         "pdf_buffer": pdf_buffer,
#         "filename": f"{params['tenant_name'].replace(' ', '_')}_contract.pdf"
#     }



# from fpdf import FPDF
# import io

# def generate_contract_pdf(params, query_gemini_func):
#     required_fields = ["tenant_name", "landlord_name", "property_address", "unit", "start_date", "end_date", "rent", "security_deposit"]
#     missing = [f for f in required_fields if not params.get(f)]
#     if missing:
#         return {"status": "error", "error": f"Missing fields: {', '.join(missing)}"}

# #     prompt = f"""
# # Write a legally formatted residential rental agreement with the following details:

# # - Tenant Name: {params['tenant_name']}
# # - Landlord Name: {params['landlord_name']}
# # - Property Address: {params['property_address']}
# # - Unit: {params['unit']}
# # - Start Date: {params['start_date']}
# # - End Date: {params['end_date']}
# # - Monthly Rent: ${params['rent']}
# # - Security Deposit: ${params['security_deposit']}

# # Include standard clauses for: lease term, rent, security deposit, maintenance, utilities, pets, subletting, termination, governing law, and signatures. 
# # """

#     prompt = f"""
# THIS AGREEMENT made this [FILL IN with day] Day of [FILL IN with month], [FILL IN with year], by and between [FILL IN with landlord name or company], herein called "Landlord," and [FILL IN with tenant name], herein called "Tenant." Landlord hereby agrees to rent to Tenant the dwelling located at [FILL IN with property address] under the following terms and conditions.

# 1. FIXED-TERM AGREEMENT (LEASE):
# Tenant agrees to lease this dwelling for a fixed term of [FILL IN with lease term, e.g., one year], beginning [FILL IN with start date] and ending [FILL IN with end date]. Upon expiration, this Agreement shall become a month-to-month agreement AUTOMATICALLY, UNLESS either party notifies the other in writing at least 30 days prior to expiration that they do not wish this Agreement to continue.

# 2. RENT:
# Tenant agrees to pay Landlord as base rent the sum of $[FILL IN with rent amount] per month, due on the 1st day of each month during the term. The first month's rent is due on or before move-in.

# 3. FORM OF PAYMENT:
# Tenant agrees to pay rent via [FILL IN with payment method(s), e.g., personal check, money order].

# 4. RENT PAYMENT PROCEDURE:
# Rent shall be paid by mail or in person at [FILL IN with landlord payment address], or by any method advised in writing by the Landlord.

# 5. RENT DUE DATE:
# A 3-day grace period is allowed. Rent not received by the 4th will incur a $25 late fee plus $5/day thereafter. No excuses (e.g., illness or job loss) are accepted.

# 6. BAD-CHECK SERVICING CHARGE:
# Tenant will pay a $25 fee for dishonored checks. Future rent must be paid in cash or money order if this occurs.

# 7. SECURITY DEPOSIT:
# Tenant shall pay a $[FILL IN with deposit amount] deposit to be held for damages and refundable within 60 days after vacating, less deductions. It is not to be used for rent.

# 8. CLEANING FEE:
# A $200 minimum cleaning fee will be charged if the property is not returned in the same condition.

# 9. REMOVAL OF LANDLORD'S PROPERTY:
# Unauthorized removal of Landlord's property will be considered abandonment and termination of this agreement.

# 10. VEHICLES & GARAGE USE:
# Tenant may keep [FILL IN with number of vehicles] vehicle(s) on premises. No boats or trailers unless written permission is obtained.

# 11. UTILITIES:
# Landlord pays: water, sewer, garbage  
# Tenant pays: electricity, gas, heating, phone, and all other utilities  
# Unpaid tenant bills may be deducted from the deposit.

# 12. NOTIFICATION OF SERIOUS BUILDING PROBLEMS:
# Tenant agrees to promptly notify Landlord of leaks, cracks, termite activity, or other serious structural issues. Failure to do so may result in financial responsibility.

# 13. PETS:
# Pets are allowed only with written permission. Pet rent is $25/month. A pet-application form is required. Service animals are allowed with written notice. Tenant is responsible for cleanliness, control, and nuisance behavior.

# 14. FULL DISCLOSURE:
# Tenant affirms full understanding of the terms and agrees to abide by all conditions.

# Accepted this [FILL IN with day] day of [FILL IN with month], [FILL IN with year].

# Tenant Signature:      Date: [FILL IN with date]

# Landlord-Manager Signature:   Date: [FILL IN with date]



# **Residence Information:**
# This Residence is called Rady Apartments. The address is (619 Vincent Ave, San Diego, CA 92122)
# Email to contact the property manager is (rady@radyapartments.com)
# Phone number to contact the property manager is (619) 123-4567

# * The contract template is above here, follow the template closely and fill in the information in the brackets with the actual values. and if those values are not available, just pick a random choice for it.*
#     """

#     markdown = query_gemini_func([{"role": "user", "content": prompt}])

#     # === Generate PDF in memory ===
#     pdf = FPDF()
#     pdf.add_page()
#     pdf.set_font("Arial", size=12)
#     for line in markdown.splitlines():
#         pdf.multi_cell(0, 10, line.strip())

#     pdf_bytes = pdf.output(dest='S').encode('latin1')  # FPDF returns str, encode it

#     return {
#         "status": "success",
#         "message": markdown,
#         "pdf_bytes": pdf_bytes
#     }

from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.units import inch
from io import BytesIO
import re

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

** NOTE: remove the brackets and fill in the information in the brackets with the actual values. and if those values are not available, just pick a random choice for it.**

RESIDENTIAL LEASE AGREEMENT

THIS RESIDENTIAL LEASE AGREEMENT ("Agreement") is made and entered into this [____] day of [____________], 20[____], by and between BOB SMITH, residing at 456 Main Street, San Diego, CA 92101, herein referred to as "Landlord", and [fill me], residing at [fill me], herein referred to as "Tenant". Collectively referred to as the "Parties."

1. PREMISES:
Landlord hereby leases to Tenant the real property and improvements located at [fill me], Unit [fill me], San Diego, California, 92[fill me] (the "Premises"), for residential purposes only.

2. TERM:
This lease shall commence on [fill me] ("Commencement Date") and shall terminate on [fill me] ("Termination Date"), unless sooner terminated in accordance with the provisions herein. Upon expiration, this lease will automatically convert to a month-to-month tenancy unless either party provides thirty (30) days' written notice of termination.

3. RENT:
Tenant agrees to pay Landlord base rent in the amount of $1,000.00 per month, due on or before the 1st calendar day of each month, without demand, deduction, or offset, at Landlord's designated address or through the following method: [fill me].

4. LATE FEES AND RETURNED CHECKS:
If rent is not received by the 5th calendar day of the month, Tenant shall incur a late fee of $50. An additional late charge of $5 per day will accrue until payment is received. Returned checks will incur a fee of $35 per incident, and all future payments may be required in certified funds.

5. SECURITY DEPOSIT:
Tenant shall pay a security deposit in the amount of [fill me], due prior to occupancy. This deposit shall be held in trust by the Landlord and may be applied to unpaid rent, cleaning, and damages beyond normal wear and tear. Within twenty-one (21) calendar days after Tenant vacates the Premises, Landlord will return the remaining deposit, with an itemized statement of any deductions.

6. USE OF PREMISES:
Tenant shall use the Premises solely for residential purposes and shall not conduct any commercial activities or sublet without prior written consent of the Landlord. Occupancy is limited to the Tenant and the following occupants: [fill me]. No other persons may reside at the Premises without Landlord's written approval.

7. UTILITIES:
Tenant shall be responsible for payment of all utilities and services connected to the Premises, including but not limited to:
- Water/Sewer
- Electricity
- Gas
- Trash Collection
- Cable/Internet
- Telephone

Landlord is responsible for: [fill me, e.g., HOA dues, landscaping, etc.]

8. PET POLICY:
Pets are permitted only with prior written consent from Landlord. Tenant shall pay a one-time non-refundable pet fee of $100 per pet. Tenant is limited to 2 domesticated animals under 50 lbs. No aggressive breeds permitted. Tenant is liable for all damages or injuries caused by pets and must clean waste immediately. Landlord reserves the right to revoke pet privileges for repeated disturbances or damage.

9. MAINTENANCE AND REPAIRS:
Tenant shall keep the Premises, including all appliances, plumbing, electrical systems, fixtures, and landscaping, clean and in good order. Tenant shall promptly notify Landlord in writing of any condition requiring repair. Tenant shall not paint, alter, or modify the Premises without written permission. Landlord shall be responsible for repairs not caused by Tenant's misuse, neglect, or negligence.

10. RIGHT OF ENTRY:
Landlord or its agents may enter the Premises with at least twenty-four (24) hours' prior notice for inspections, repairs, maintenance, appraisals, or to show the Premises to prospective buyers or tenants. No notice is required for emergencies.

11. CONDITION OF PREMISES:
Tenant acknowledges that they have inspected the Premises and accepts it in its present condition. A move-in checklist shall be completed and signed by both Parties within three (3) days of occupancy.

12. ALTERATIONS:
Tenant shall not make any alterations, improvements, or additions to the Premises without Landlord's prior written consent. All improvements made by Tenant with consent shall become the property of the Landlord upon termination, unless agreed otherwise.

13. INSURANCE:
Tenant is advised to obtain renter's insurance for personal property and liability coverage. Landlord shall not be liable for loss or damage to Tenant's personal property.

14. ASSIGNMENT AND SUBLETTING:
Tenant shall not assign this Agreement or sublet any portion of the Premises without prior written consent of the Landlord. Unauthorized subletting shall be grounds for immediate termination.

15. RULES AND REGULATIONS:
Tenant shall comply with any rules and regulations imposed by the Landlord or HOA, including quiet hours, waste disposal, and parking. Violations may be subject to warnings, fines, or termination.

16. DAMAGE AND DESTRUCTION:
If the Premises are partially destroyed by fire, flood, or other casualty not caused by Tenant, rent shall be abated in proportion to the unusable portion. If the Premises are wholly destroyed, either Party may terminate this lease with written notice.

17. DEFAULT:
Tenant shall be in default if rent is not paid when due, if Tenant abandons the Premises, or violates any provision herein. Upon default, Landlord may terminate this Agreement, serve a 3-day notice to pay or quit, and pursue all legal remedies including eviction.

18. ABANDONMENT:
If Tenant is absent for 15 consecutive days without prior written notice and rent remains unpaid, the Premises shall be deemed abandoned. Landlord may enter, remove possessions, and re-let the Premises.

19. GOVERNING LAW:
This Agreement shall be governed by and construed in accordance with the laws of the State of California. Venue for any disputes shall be in San Diego County.

20. ATTORNEY'S FEES:
In any legal action arising from this Agreement, the prevailing party shall be entitled to recover reasonable attorney's fees and costs.

21. NOTICES:
All notices shall be in writing and delivered personally, by certified mail, or email (if confirmed received) to:
- Landlord: 456 Main Street, San Diego, CA 92101 | bob@example.com
- Tenant: [fill me]

22. SEVERABILITY:
If any provision of this Agreement is determined to be invalid or unenforceable, the remaining provisions shall remain in full force and effect.

23. WAIVER:
No waiver of any term or condition shall be deemed a continuing waiver or a waiver of any subsequent breach.

24. ENTIRE AGREEMENT:
This Agreement constitutes the entire agreement between the Parties and supersedes all prior oral or written agreements. Any modifications must be in writing and signed by both Parties.

25. ADDITIONAL TERMS:
- Smoking is prohibited inside the Premises.
- Tenant shall not tamper with smoke detectors or carbon monoxide alarms.
- Tenant agrees to test detectors monthly and replace batteries when needed.
- Tenant shall not interfere with neighbors' quiet enjoyment of their homes.
- Parking: 1 assigned parking spot (#[fill me]) is included. No inoperable vehicles permitted.
- Tenant shall not engage in criminal activity on or near the Premises.
- Lease renewal terms must be initiated 60 days prior to expiration.

IN WITNESS WHEREOF, the Parties hereto have executed this Lease Agreement as of the day and year first written above.

LANDLORD:

Signature: ____________________________  
Name: Rady Apartments
Phone: (123) 456-7890  
Email: rady@radyapartments.com  
Date: ___________________

TENANT:

Signature: ____________________________  
Name: [fill me]  
Phone: [fill me]  
Email: [fill me]  
Date: ___________________
"""

    markdown = query_gemini_func([{"role": "user", "content": prompt}], max_tokens=10000)


    # === Generate styled PDF in memory ===
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CustomTitle', fontSize=16, alignment=TA_CENTER, spaceAfter=12, leading=20))
    styles.add(ParagraphStyle(name='SubTitle', fontSize=11, alignment=TA_CENTER, italic=True, spaceAfter=10))
    styles.add(ParagraphStyle(name='ClauseHeading', fontSize=11, leading=14, spaceBefore=12, spaceAfter=6, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='CustomBodyText', fontSize=10.5, leading=13, alignment=TA_JUSTIFY))

    story = []
    story.append(Paragraph("RESIDENTIAL RENTAL AGREEMENT", styles['CustomTitle']))
    story.append(Paragraph("(Legally Binding Contract)", styles['SubTitle']))
    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=1, color="#000000"))
    story.append(Spacer(1, 12))

    # Parse lines and style them accordingly
    for line in markdown.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 8))
        elif re.match(r"^\d+\.\s", stripped):
            story.append(Paragraph(stripped, styles["ClauseHeading"]))
        else:
            story.append(Paragraph(stripped, styles["CustomBodyText"]))
            story.append(Spacer(1, 4))

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color="#0077cc"))
    story.append(Paragraph("Generated with AI — please review before use.", styles['SubTitle']))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    return {
        "status": "success",
        "message": markdown,
        "pdf_bytes": pdf_bytes
    }
