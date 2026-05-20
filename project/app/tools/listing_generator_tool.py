# import os
# import pandas as pd
# from tools.image_describer_tool import describe_image

# def generate_listing(params, query_gemini_func, csv_path=None, www_dir=None):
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

# ** NOTE:
# 1. Do not say (√📝 Draft for unit101 generated with photo descriptions (not saved). (Uploaded photo described but not saved)_) (_Here is a detailed description of the photo:)
# 2. If there are photos that user upload make sure to describe them and join them professionally and elegantly to the listing. 
# """
    


#     listing_markdown = query_gemini_func([{"role": "user", "content": listing_prompt}], max_tokens=800)

#     # === Process uploaded photos in-place (no save)
#     photo_section = ""
#     descriptions = []
#     for fileinfo in params.get("photos", []):
#         image_path = fileinfo["datapath"]  # Use temp path directly

#         try:
#             result = describe_image({"image_path": image_path}, query_gemini_func)
#             caption = result["markdown"].strip() if result.get("status") == "success" else "No description available."
#         except Exception as e:
#             caption = f"❌ Error describing image: {str(e)}"

#     photo_section = "\n".join(descriptions)

#     # === Final combined markdown
#     combined_md = f"{photo_section}\n\n{listing_markdown}".strip()

#     return {
#         "status": "generated",
#         "property_id": property_id,
#         "listing_markdown": combined_md,
#     }



import os
import pandas as pd
from tools.image_describer_tool import describe_image

def generate_listing(params, query_gemini_func, csv_path=None, www_dir=None):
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

    # === 1. Describe images first ===
    photo_captions = []
    for fileinfo in params.get("photos", []):
        image_path = fileinfo["datapath"]
        try:
            result = describe_image({"image_path": image_path}, query_gemini_func)
            caption = result["markdown"].strip() if result.get("status") == "success" else "No description available."
        except Exception as e:
            caption = f"❌ Error describing image: {str(e)}"
        photo_captions.append(caption)

    # === 2. Build prompt with photo descriptions ===
    photo_desc_section = ""
    if photo_captions:
        photo_desc_section = (
            "The following are descriptions of photos of the apartment. "
            "Please reference and elegantly weave these details into the listing, "
            "complementing the written description and making the listing feel cohesive and visually rich:\n\n"
        )
        for idx, caption in enumerate(photo_captions, 1):
            photo_desc_section += f"Photo {idx}: {caption}\n"

    listing_prompt = f"""

    You are a professional real estate copywriter. Write a single, flowing, engaging, and elegant property listing for a rental apartment, as if for a luxury real estate website. 
    Do NOT use markdown headings or bullet points. Instead, write in beautiful, natural paragraphs that highlight the apartment's features, amenities, and neighborhood, and elegantly reference the following photo descriptions:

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

    {photo_desc_section}

    **Instructions:**
    Write the listing in rich, detailed markdown with the following structure:
    1. **Headline** — A catchy title with rent highlight.
    2. **Summary Tagline**
    3. **Overview Section**
    4. **Amenities**
    5. **Neighborhood**
    6. **Tour Call-to-Action**

    - Elegantly reference the photo descriptions above, weaving them into the narrative so the reader can visualize the space.
    - Do NOT simply list the captions; instead, use them to enhance the story and appeal of the apartment.
    """

    # === 3. Generate the listing ===
    listing_markdown = query_gemini_func([{"role": "user", "content": listing_prompt}], max_tokens=1200)

    return {
        "status": "generated",
        "property_id": property_id,
        "listing_markdown": listing_markdown.strip(),
        "message": f"Listing for {property_id} generated with photo descriptions."
    }
