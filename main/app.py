import warnings
warnings.filterwarnings('ignore')
import os
os.environ['GRADIO_SERVER_PORT'] = '3000'
from flask import Flask, request, jsonify
from process.download_data import download_and_extract_dataset
from process.preprocess import preprocess_data
from utils.api import fetch_response
from frontend.build import get_ui
import gradio as gr
import threading

# Flask Integration
app = Flask(__name__)

# Download data if not exists
data_path = download_and_extract_dataset(
    url="https://www.kaggle.com/api/v1/datasets/download/shilongzhuang/telecom-customer-churn-by-maven-analytics",
    download_path="data",
    filename="telecom_churn.zip"
)

# Preprocess and Save the file 
data_path, df = preprocess_data(data_path, export_path="data")

# Get Frontend
demo = get_ui(df)

def run_gradio():
    demo.launch(
        share=False,
        show_api=False,
        inbrowser=False,
        prevent_thread_lock=True 
    )
    
threading.Thread(target=run_gradio, daemon=True).start()

def handle_request(data):
    """
    Parse JSON payload, call fetch_response, 
    and return the model's reply.
    """
    model = data.get("model", "nvidia/nvidia-nemotron-nano-9b-v2")

    # Prefer messages if provided, else fallback to prompt
    if "messages" in data:
        messages = data["messages"]
    else:
        user_prompt = data.get("prompt", "Hi")
        messages = [{"role": "user", "content": user_prompt}]

    return fetch_response(model, messages)

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    """
    Flask endpoint: accepts JSON { "model": "...", "prompt": "..." }
    and returns { "response": "..." }
    """
    try:
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON payload"}), 400

        reply = handle_request(payload)
        return jsonify({"response": reply})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/")
def home():
    return "Flask is running!"

# Run the Flask App
# ----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)