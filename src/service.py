import tempfile
from pathlib import Path, PurePath

import torch
from pdf2image import convert_from_path
from PIL import Image
from transformers import (
    AutoProcessor,
    Qwen2_5_VLForConditionalGeneration,
    TorchAoConfig,
)

PATH = PurePath("input/test.pdf")
PYTORCH_ENABLE_MPS_FALLBACK = 1
quantization_config = TorchAoConfig("int4_weight_only", group_size=128)
device = (
    torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
)


model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-VL-7B-Instruct",
    torch_dtype=torch.float16,
    device_map="cpu",
    attn_implementation="sdpa",
    quantization_config=quantization_config,
).to(device)
processor = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-7B-Instruct")

print(type(processor))

with tempfile.TemporaryDirectory() as path:
    print(path)
    images_from_path = convert_from_path(PATH, output_folder=path)

    # This method will show image in any image viewer
    images_from_path[0].show()

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "url": "https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/pipeline-cat-chonk.jpeg",
                },
                {"type": "text", "text": "Describe this image."},
            ],
        },
    ]

    inputs = processor.apply_chat_template(
        messages,
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    ).to(device)

    generated_ids = model.generate(**inputs, max_new_tokens=128)
    generated_ids_trimmed = [
        out_ids[len(in_ids) :]
        for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    output_text = processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )
    print(output_text)
