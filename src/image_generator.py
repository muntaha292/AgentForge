import os
import base64
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")


def generate_image(prompt):
    if not API_TOKEN or not ACCOUNT_ID:
        print("Cloudflare credentials missing in .env")
        return

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )

    headers = {"Authorization": f"Bearer {API_TOKEN}"}

    try:
        response = requests.post(
            url,
            headers=headers,
            json={"prompt": prompt},
            timeout=180
        )

        if not response.ok:
            print("Error:", response.text)
            return

        data = response.json()
        image_data = base64.b64decode(data["result"]["image"])

        output = Path(__file__).resolve().parent.parent / "generated_image.jpg"
        output.write_bytes(image_data)

        print("Image generated successfully!")
        print("Saved as:", output)
        return image_data

    except Exception as e:
        print("Image generation error:", e)
        return None


if __name__ == "__main__":
    prompt = input("Enter image description: ")
    generate_image(prompt)
