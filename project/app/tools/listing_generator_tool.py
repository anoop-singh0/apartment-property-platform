# import os
# import shutil
# import pandas as pd

# def generate_listing(params, query_gemini_func, www_dir, csv_path=None):
#     """
#     Generates a listing draft from apartment data and saves it for human review.
#     Only publishes when explicitly approved.
#     """
#     if csv_path is None:
#         BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#         csv_path = os.path.join(BASE_DIR, "..", "database", "apartments.csv")

#     if not os.path.exists(csv_path):
#         return {"error": f"Missing apartment CSV at {csv_path}"}

#     df = pd.read_csv(csv_path)
#     property_id = params.get("property_id")
#     if not property_id:
#         return {"error": "No property_id provided."}

#     match = df[df["id"] == property_id]
#     if match.empty:
#         return {"error": f"No listing found for property ID: {property_id}"}

#     row = match.iloc[0]
#     features = row["features"].replace(";", ", ") if "features" in row else ""
#     prop = {
#         "name": row["name"],
#         "bed": int(row["bed"]),
#         "bath": int(row["bath"]),
#         "sqft": int(row["sqft"]),
#         "features": features
#     }

#     # === Build prompt ===
#     listing_prompt = f"""
# You are a professional real estate copywriter writing for a luxury apartment website. 
# Your task is to craft a **long-form, compelling markdown listing** for a rental property. 
# Your tone should be elegant yet friendly, designed to appeal to young professionals and families.

# **Residence Information:**
# This Residence is called Rady Apartments. The address is (619 Vincent Ave, San Diego, CA 92122)
# Email to contact the property manager is (rady@radyapartments.com)
# Phone number to contact the property manager is (619) 123-4567

# **Property Details:**
# - Name: {prop['name']}
# - Bedrooms: {prop['bed']}
# - Bathrooms: {prop['bath']}
# - Square Footage: {prop['sqft']}
# - Features: {prop['features']}

# **Instructions:**
# Write the listing in rich, detailed markdown with the following structure:
# 1. **Headline** — A catchy title with rent highlight.
# 2. **Summary Tagline**
# 3. **Overview Section**
# 4. **Amenities**
# 5. **Neighborhood**
# 6. **Tour Call-to-Action**

# ** Fill in any [ ] with the correct information.
# """

#     markdown = query_gemini_func([{"role": "user", "content": listing_prompt}], max_tokens=1200)

#     # === Handle Photos ===
#     photo_md = ""
#     if "photos" in params and params["photos"]:
#         os.makedirs(www_dir, exist_ok=True)
#         for fileinfo in params["photos"]:
#             filename = os.path.basename(fileinfo["datapath"])
#             dest = os.path.join(www_dir, filename)
#             shutil.copyfile(fileinfo["datapath"], dest)
#             photo_md += f"![Apartment Photo](/static/{filename})\n\n"

#     combined_md = photo_md + markdown

#     # === Save draft ===
#     os.makedirs("drafts", exist_ok=True)
#     draft_path = os.path.join("drafts", f"{property_id}.md")
#     with open(draft_path, "w") as f:
#         f.write(combined_md)

#     return {
#         "status": "awaiting_approval",
#         "draft_path": draft_path,
#         "message": f"📝 Draft created for {property_id}. Please review and approve or provide feedback.",
#         "listing_markdown": combined_md
#     }

# def load_draft(property_id):
#     path = os.path.join("drafts", f"{property_id}.md")
#     if not os.path.exists(path):
#         return {"error": f"No draft found for {property_id}"}
#     with open(path) as f:
#         return {"markdown": f.read(), "status": "loaded"}

# def publish_listing(property_id):
#     draft_path = os.path.join("drafts", f"{property_id}.md")
#     published_path = os.path.join("published", f"{property_id}.md")
#     if not os.path.exists(draft_path):
#         return {"error": f"Draft not found for {property_id}"}

#     os.makedirs("published", exist_ok=True)
#     shutil.copyfile(draft_path, published_path)
#     return {
#         "status": "published",
#         "message": f"✅ Listing for {property_id} has been published.",
#         "published_path": published_path
#     }

# def request_changes(property_id, feedback):
#     feedback_path = os.path.join("drafts", f"{property_id}_feedback.txt")
#     with open(feedback_path, "w") as f:
#         f.write(feedback)
#     return {
#         "status": "feedback_requested",
#         "message": f"❌ Feedback submitted for {property_id}. Awaiting revisions.",
#         "feedback_path": feedback_path
#     }

# def apply_feedback(property_id, revised_markdown):
#     draft_path = os.path.join("drafts", f"{property_id}.md")
#     with open(draft_path, "w") as f:
#         f.write(revised_markdown)
#     return {
#         "status": "revised",
#         "message": f"✏️ Draft for {property_id} has been updated with feedback.",
#         "draft_path": draft_path
#     }



import os
import shutil
import pandas as pd
from tools.image_describer_tool import describe_image  # <-- import your tool

def generate_listing(params, query_gemini_func, www_dir, csv_path=None):
    if csv_path is None:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(BASE_DIR, "..", "database", "apartments.csv")

    if not os.path.exists(csv_path):
        return {"error": f"Missing apartment CSV at {csv_path}"}

    df = pd.read_csv(csv_path)
    property_id = params.get("property_id")
    if not property_id:
        return {"error": "No property_id provided."}

    match = df[df["id"] == property_id]
    if match.empty:
        return {"error": f"No listing found for property ID: {property_id}"}

    row = match.iloc[0]
    features = row["features"].replace(";", ", ") if "features" in row else ""
    prop = {
        "name": row["name"],
        "bed": int(row["bed"]),
        "bath": int(row["bath"]),
        "sqft": int(row["sqft"]),
        "features": features
    }

    # === Build prompt ===
    listing_prompt = f"""
You are a professional real estate copywriter writing for a luxury apartment website. 
Your task is to craft a **long-form, compelling markdown listing** for a rental property. 
Your tone should be elegant yet friendly, designed to appeal to young professionals and families.

**Residence Information:**
This Residence is called Rady Apartments. The address is (619 Vincent Ave, San Diego, CA 92122)
Email to contact the property manager is (rady@radyapartments.com)
Phone number to contact the property manager is (619) 123-4567

**Property Details:**
- Name: {prop['name']}
- Bedrooms: {prop['bed']}
- Bathrooms: {prop['bath']}
- Square Footage: {prop['sqft']}
- Features: {prop['features']}

**Instructions:**
Write the listing in rich, detailed markdown with the following structure:
1. **Headline** — A catchy title with rent highlight.
2. **Summary Tagline**
3. **Overview Section**
4. **Amenities**
5. **Neighborhood**
6. **Tour Call-to-Action**
"""

    listing_markdown = query_gemini_func([{"role": "user", "content": listing_prompt}], max_tokens=1200)

    # === Process and describe uploaded photos ===
    photo_section = ""
    if "photos" in params and params["photos"]:
        os.makedirs(www_dir, exist_ok=True)
        descriptions = []
        for idx, fileinfo in enumerate(params["photos"], start=1):
            filename = os.path.basename(fileinfo["datapath"])
            dest_path = os.path.join(www_dir, filename)
            shutil.copyfile(fileinfo["datapath"], dest_path)

            # Generate image caption
            try:
                result = describe_image({"image_path": dest_path}, query_gemini_func)
                caption = result["markdown"].strip() if result.get("status") == "success" else "No description available."
            except Exception as e:
                caption = f"❌ Error describing image: {str(e)}"

            descriptions.append(f"![Apartment Photo](/static/{filename})\n\n_{caption}_\n")

        photo_section = "\n".join(descriptions)

    # === Combine final content
    combined_md = f"{photo_section}\n\n{listing_markdown}".strip()

    # === Save draft
    os.makedirs("drafts", exist_ok=True)
    draft_path = os.path.join("drafts", f"{property_id}.md")
    with open(draft_path, "w") as f:
        f.write(combined_md)

    return {
        "status": "awaiting_approval",
        "draft_path": draft_path,
        "message": f"📝 Draft created for {property_id} with photo descriptions.",
        "listing_markdown": combined_md
    }



def load_draft(property_id):
    path = os.path.join("drafts", f"{property_id}.md")
    if not os.path.exists(path):
        return {"error": f"No draft found for {property_id}"}
    with open(path) as f:
        return {"markdown": f.read(), "status": "loaded"}

def publish_listing(property_id):
    draft_path = os.path.join("drafts", f"{property_id}.md")
    published_path = os.path.join("published", f"{property_id}.md")
    if not os.path.exists(draft_path):
        return {"error": f"Draft not found for {property_id}"}

    os.makedirs("published", exist_ok=True)
    shutil.copyfile(draft_path, published_path)
    return {
        "status": "published",
        "message": f"✅ Listing for {property_id} has been published.",
        "published_path": published_path
    }

def request_changes(property_id, feedback):
    feedback_path = os.path.join("drafts", f"{property_id}_feedback.txt")
    with open(feedback_path, "w") as f:
        f.write(feedback)
    return {
        "status": "feedback_requested",
        "message": f"❌ Feedback submitted for {property_id}. Awaiting revisions.",
        "feedback_path": feedback_path
    }

def apply_feedback(property_id, revised_markdown):
    draft_path = os.path.join("drafts", f"{property_id}.md")
    with open(draft_path, "w") as f:
        f.write(revised_markdown)
    return {
        "status": "revised",
        "message": f"✏️ Draft for {property_id} has been updated with feedback.",
        "draft_path": draft_path
    }