import json
import os
from PIL import Image
from sentence_transformers import SentenceTransformer


def main():
    # Load the index file
    try:
        with open("pages/index.json", "r") as f:
            page_files = json.load(f)
    except FileNotFoundError:
        print("pages/index.json not found. Please ensure it exists.")
        return

    # Initialize the CLIP model
    print("Loading CLIP model...")
    model = SentenceTransformer("clip-ViT-B-32")

    embeddings_data = []

    print(f"Found {len(page_files)} pages to process.")

    for page_file in page_files:
        page_path = os.path.join("pages", page_file)

        if not os.path.exists(page_path):
            print(f"Warning: {page_path} does not exist. Skipping.")
            continue

        try:
            with open(page_path, "r") as f:
                page_data = json.load(f)
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {page_path}. Skipping.")
            continue

        title = page_data.get("title", "")
        content = page_data.get("content", [])

        for item in content:
            if item.get("type") == "image":
                filename = item.get("filename")
                if not filename:
                    continue

                image_path = os.path.join("images", filename)

                if not os.path.exists(image_path):
                    print(f"Warning: Image {image_path} not found. Skipping.")
                    continue

                try:
                    with Image.open(image_path) as img:
                        width, height = img.size
                        # Generate embedding
                        embedding = model.encode(img).tolist()

                        embeddings_data.append(
                            {
                                "filename": filename,
                                "title": title,
                                "width": width,
                                "height": height,
                                "embed": embedding,
                            }
                        )
                        print(f"Processed {filename}")
                except Exception as e:
                    print(f"Error processing {filename}: {e}")

    # Save embeddings to file
    with open("embeddings.json", "w") as f:
        json.dump(embeddings_data, f)

    print(f"Successfully saved {len(embeddings_data)} embeddings to embeddings.json")


if __name__ == "__main__":
    main()
