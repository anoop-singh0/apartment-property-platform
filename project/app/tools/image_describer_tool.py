# tools/image_describer_tool.py
import os
import google.generativeai as genai

def describe_image(params, query_gemini_func):
    image_path = params.get("image_path")
    if not image_path or not os.path.exists(image_path):
        return {"status": "error", "error": "Missing or invalid image path."}

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("models/gemini-2.0-flash")

    with open(image_path, "rb") as f:
        image_data = f.read()

    response = model.generate_content(
        [
            {"mime_type": "image/jpeg", "data": image_data},
            "Describe this photo in detail. Include furniture, lighting, mood, view, and decor style."
        ]
    )

    return {"status": "success", "markdown": response.text}