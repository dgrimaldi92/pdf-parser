from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModel, AutoTokenizer, BitsAndBytesConfig

from src.openGVL.build_transform import build_transform
from src.openGVL.dynamic_preprocess import dynamic_preprocess

IMAGE_PATH = Path("input/Screenshot from 2025-08-29 13-30-09.png")

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
)

path = "OpenGVLab/InternVL3_5-8B"
model = AutoModel.from_pretrained(
    path,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    use_flash_attn=True,
    trust_remote_code=True,
    device_map="auto",
    quantization_config=quantization_config,
).eval()


def load_image(input_size: int = 448, max_num: int = 12) -> torch.Tensor:
    image = Image.open(IMAGE_PATH).convert("RGB")
    transform = build_transform(input_size=input_size)
    images = dynamic_preprocess(
        image,
        image_size=input_size,
        max_num=max_num,
    )
    pixel_values = [transform(image) for image in images]
    return torch.stack(pixel_values)


tokenizer = AutoTokenizer.from_pretrained(path, trust_remote_code=True, use_fast=True)
# set the max number of tiles in `max_num`
pixel_values = load_image(max_num=12).to(torch.bfloat16).cuda()
generation_config = {"max_new_tokens": 2048, "do_sample": True}

# pure-text conversation (纯文本对话)
question = "<image>\nConvert this mind-map page to nested markdown. Not repeat header"
response = model.chat(tokenizer, pixel_values, question, generation_config)
print(f"User: {question}\nAssistant: {response}")
