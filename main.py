import json
from model import run_inference

image_path ="YOUR_IMAGE_PATH"
try:
    with open(image_path, "rb") as f:
        image_bytes = f.read()
except FileNotFoundError:
    raise SystemExit(f"Could not find image at {image_path}")

print(f"Loaded image: {image_path} ({len(image_bytes)} bytes)")

print("\nRunning inference....")
result = run_inference(image_bytes)

print("\nOUTPUT : \n")

if isinstance(result, dict):
    print(json.dumps(result, indent=2))
else:
    print(str(result))

print("\nInference completed successfully!")