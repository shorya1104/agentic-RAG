from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

import torch

MODEL_PATH = (
    "./models_local/qwen/qwen2.5-3b"
)

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    torch_dtype="auto",
    device_map="auto"
)

prompt = "Explain MQTT in 5 lines."

messages = [
    {
        "role":"user",
        "content":prompt
    }
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

inputs = tokenizer(
    text,
    return_tensors="pt"
).to(model.device)

outputs = model.generate(
    **inputs,
    max_new_tokens=150
)

response = tokenizer.decode(
    outputs[0],
    skip_special_tokens=True
)

print(response)