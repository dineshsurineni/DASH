import os
import subprocess
import zipfile

def download_and_extract_dataset(url, download_path="data", filename="dataset.zip"):
    os.makedirs(download_path, exist_ok=True)
    zip_path = os.path.join(download_path, filename)

    if any(fname.endswith(".csv") or fname.endswith(".xlsx") for fname in os.listdir(download_path)):
        print("Dataset already exists, skipping download.")
        return f"{download_path}/telecom_customer_churn.csv"

    if not os.path.exists(zip_path):
        print("Downloading dataset...")
        subprocess.run(
            ["curl", "-L", "-o", zip_path, url],
            check=True
        )
    else:
        print("Zip file already exists, skipping download.")

    if not os.path.exists(f"{download_path}/telecom_customer_churn.csv"):
        print("Extracting dataset...")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(download_path)

    print(f"Dataset ready in: {download_path}")
    
    return f"{download_path}/telecom_customer_churn.csv"
