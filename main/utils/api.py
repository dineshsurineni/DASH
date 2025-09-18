from openai import OpenAI
import concurrent.futures


# Configurations
BASE_URL = "https://integrate.api.nvidia.com/v1"

API_KEYS = [
    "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"
    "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",
    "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",
]

REQUEST_TIMEOUT = 10  


# Core Functions
def send_request(model, messages, api_key):
    """
    Make a single API request with chat history (list of messages).
    messages format:
    [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi, how can I help?"},
        {"role": "user", "content": "Explain churn rate"}
    ]
    """
    client = OpenAI(base_url=BASE_URL, api_key=api_key)
    return client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.6,
        top_p=0.7,
        stream=False
    )

def fetch_response(model="nvidia/nvidia-nemotron-nano-9b-v2", messages=None, key_idx=0, retries=0):
    """
    Recursive function with timeout handling and API key rotation.
    messages must be a list of dicts (chat history).
    """

    if messages is None:
        messages = [{"role": "user", "content": "Hi"}]

    if retries > len(API_KEYS) * 5:
        raise RuntimeError("Too many failed attempts, aborting.")

    current_key = API_KEYS[key_idx]

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(send_request, model, messages, current_key)
            response = future.result(timeout=REQUEST_TIMEOUT)  # enforce timeout

        return response.choices[0].message.content

    except concurrent.futures.TimeoutError:
        next_key_idx = (key_idx + 1) % len(API_KEYS)
        return fetch_response(model, messages, next_key_idx, retries + 1)

    except Exception:
        next_key_idx = (key_idx + 1) % len(API_KEYS)
        return fetch_response(model, messages, next_key_idx, retries + 1)


if __name__ == "__main__":
    chat_history = [
        {"role": "system", "content": "You are a helpful assistant who answers clearly."},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there! How can I assist you?"},
        {"role": "user", "content": "Can you explain churn rate in business?"}
    ]

    reply = fetch_response("nvidia/nvidia-nemotron-nano-9b-v2", chat_history)
    print("LLLM:", reply)
    chat_history.append({"role": "assistant", "content": reply})
