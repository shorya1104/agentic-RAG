import time
import os
import requests
import logging
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

from config.logging_config import get_logger
from config.settings import LLM_MODEL_PATH

logger = get_logger(__name__)

LLM_API_URL = os.environ.get("LLM_API_URL")

# Only load local model if API URL is not provided
if not LLM_API_URL:
    logger.info(f"[llm] Loading tokenizer from: {LLM_MODEL_PATH}")
    t0 = time.time()
    tokenizer = AutoTokenizer.from_pretrained(str(LLM_MODEL_PATH), trust_remote_code=True)
    logger.info(f"[llm] Tokenizer loaded in {round(time.time()-t0, 2)}s")

    logger.info(f"[llm] Loading model — device={'cuda' if torch.cuda.is_available() else 'cpu'}")
    t1 = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        str(LLM_MODEL_PATH),
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
        trust_remote_code=True
    )
    logger.info(f"[llm] Model loaded in {round(time.time()-t1, 2)}s — device={model.device}")
else:
    logger.info(f"[llm] Using external LLM API at {LLM_API_URL} - Skipping local model load")
    # Load tokenizer just for local processing if needed, though an API handles tokenization
    # We will just rely on the API.


def generate_response(prompt: str, max_tokens: int = 512) -> str:
    """Generate a response from the LLM, either locally or via API."""
    logger.debug(f"[generate_response] Prompt length={len(prompt)} chars  max_tokens={max_tokens}")

    t0 = time.time()

    if LLM_API_URL:
        # Call vLLM / OpenAI compatible endpoint
        try:
            payload = {
                "model": "qwen2.5-3b",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.2
            }
            response = requests.post(f"{LLM_API_URL}/v1/chat/completions", json=payload)
            response.raise_for_status()
            text = response.json()["choices"][0]["message"]["content"]
            elapsed = round(time.time() - t0, 2)
            logger.info(f"[generate_response] API generated response in {elapsed}s")
            return text
        except Exception as e:
            logger.error(f"[generate_response] API request failed: {e}")
            return "Error calling LLM API."

    # Local Inference
    messages = [{"role": "user", "content": prompt}]
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt").to(model.device)
    
    outputs = model.generate(
        **inputs,
        max_new_tokens=max_tokens,
        temperature=0.2,
        do_sample=True
    )
    
    input_length = inputs["input_ids"].shape[1]
    new_tokens = outputs[0][input_length:]
    response_text = tokenizer.decode(new_tokens, skip_special_tokens=True)
    elapsed = round(time.time() - t0, 2)
    
    logger.info(f"[generate_response] Local generated {len(new_tokens)} tokens in {elapsed}s")
    return response_text