import os

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import tempfile
from pathlib import PurePath

import torch
from PIL import Image
from transformers import (
    AutoProcessor,
    BitsAndBytesConfig,
    GenerationConfig,
    LlavaOnevisionForConditionalGeneration,
    LlavaOnevisionProcessor,
)

PATH = PurePath("input/test.pdf")
torch.cuda.empty_cache()

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
)
with torch.no_grad():
    model_name = "NCSOFT/VARCO-VISION-2.0-14B"
    model = LlavaOnevisionForConditionalGeneration.from_pretrained(
        model_name,
        torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        max_memory={0: "9GiB", "cpu": "60GiB"},
        quantization_config=quantization_config,
    )

    processor: LlavaOnevisionProcessor = AutoProcessor.from_pretrained(model_name)

    with tempfile.TemporaryDirectory() as path:
        image = Image.open("input/Screenshot from 2025-08-29 13-30-09.png")

        # Define a chat history and use `apply_chat_template` to get correctly formatted prompt
        # Each value in "content" has to be a list of dicts with types ("text", "image")
        conversation = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "image": f"{image.filename}",
                    },
                    {
                        "type": "text",
                        "text": "Convert this mind-map page to nested markdown. Not repeat header",
                    },
                ],
            },
        ]

        inputs = processor.apply_chat_template(
            conversation,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(model.device, torch.bfloat16)

        generate_ids = model.generate(
            **inputs,
            generation_config=GenerationConfig(max_new_tokens=1024, use_cache=False),
        )
        generate_ids_trimmed = [
            out_ids[len(in_ids) :]
            for in_ids, out_ids in zip(inputs.input_ids, generate_ids, strict=False)
        ]
        output = processor.decode(generate_ids_trimmed[0], skip_special_tokens=True)

        print(output)
