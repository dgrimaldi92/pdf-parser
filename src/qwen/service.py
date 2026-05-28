import tempfile
from pathlib import PurePath

import torch
from pdf2image import convert_from_path
from PIL import Image
from transformers import (
    AutoProcessor,
    Qwen2_5_VLForConditionalGeneration,
    Qwen2_5_VLProcessor,
    TorchAoConfig,
)

PATH = PurePath("input/test.pdf")

quantization_config = TorchAoConfig(
    "int8_weight_only",
)  # int8_weight_only


model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-VL-7B-Instruct",
    torch_dtype=torch.bfloat16,
    device_map="auto",
    quantization_config=quantization_config,
)
processor: Qwen2_5_VLProcessor = AutoProcessor.from_pretrained(
    "Qwen/Qwen2.5-VL-7B-Instruct",
)

print(type(processor))

with tempfile.TemporaryDirectory() as path:
    # images_from_path = convert_from_path(
    #     PATH,
    #     output_folder=path,
    #     transparent=True,
    #     dpi=75,
    #     use_pdftocairo=True,
    # )
    # images_from_path[0].show()
    image = Image.open("input/Screenshot from 2025-08-29 13-30-09.png")
    messages = [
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
        messages,
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    ).to(model.device)

    generated_ids = model.generate(**inputs, max_new_tokens=1024)
    generated_ids_trimmed = [
        out_ids[len(in_ids) :]
        for in_ids, out_ids in zip(inputs.input_ids, generated_ids, strict=False)
    ]
    output_text = processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )
    print(output_text)
