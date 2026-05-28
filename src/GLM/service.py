import os

from src.GLM.improve_image import ImageEnhancer
from src.GLM.prompt import prompt

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
from pathlib import Path

import torch
from loguru import logger
from PIL import Image
from transformers import (
    AutoProcessor,
    BitsAndBytesConfig,
    GenerationConfig,
)
from transformers.models.glm4v.modeling_glm4v import (
    Glm4vForConditionalGeneration,
)
from transformers.models.glm4v.processing_glm4v import (
    Glm4vProcessor,
)

PATH = Path("input_high")
PAT_PATH = Path("patologia/input")

# for file in Path("input").iterdir():
#     if ".pdf" in file.name:
#         continue
#     ImageEnhancer(file).run()

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="fp4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)
torch.cuda.empty_cache()
torch.set_num_threads(4)
with torch.no_grad():
    model_name = "THUDM/GLM-4.1V-9B-Thinking"

    model = Glm4vForConditionalGeneration.from_pretrained(
        pretrained_model_name_or_path=model_name,
        dtype=torch.bfloat16,
        device_map="auto",
        attn_implementation="sdpa",
        quantization_config=bnb_config,
        use_cache=True,
    )
    processor: Glm4vProcessor = AutoProcessor.from_pretrained(model_name, use_fast=True)

    for file in PAT_PATH.iterdir():
        image = Image.open(file)
        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an ocr specialized in italian medical student extraction. Be literal, deterministic,"
                            " and exact. You must only extract the text in ITALIAN and produce ONLY the final"
                            " output (no explanation, no analysis, no code fences, no extra text)."
                        ),
                    },
                ],
            },
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": f"{image.filename}"},
                ],
            },
        ]

    def x_mind() -> None:
        for file in PATH.iterdir():
            if "teratogenesi_iatrogena" in file.name:
                image = Image.open(file)
                messages = [
                    {
                        "role": "system",
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "You are an IMAGE→MARKDOWN converter specialized for mind-maps. Be literal, deterministic,"
                                    " and exact. You must follow the USER instructions exactly and produce ONLY the final"
                                    " Markdown headings document (no explanation, no analysis, no code fences, no extra text)."
                                ),
                            },
                        ],
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "image", "image": f"{image.filename}"},
                            {
                                "type": "text",
                                "text": prompt(
                                    "TERATOGENESI IATROGENA",
                                    "RIGHT",
                                ),
                            },
                        ],
                    },
                ]

                inputs = processor.apply_chat_template(
                    messages,
                    tokenize=True,
                    add_generation_prompt=True,
                    return_dict=True,
                    return_tensors="pt",
                ).to(model.device)
                logger.info(f"start processing {file}")
                generated_ids = model.generate(
                    **inputs,
                    generation_config=GenerationConfig(
                        max_new_tokens=8192,
                        temperature=0.25,
                        top_k=50,
                        top_p=0.85,
                        repetition_penalty=1.15,
                    ),
                )
                logger.info("finish")
                generated_ids_trimmed = [
                    out_ids[len(in_ids) :]
                    for in_ids, out_ids in zip(
                        inputs.input_ids,
                        generated_ids,
                        strict=False,
                    )
                ]
                output_text = processor.batch_decode(
                    generated_ids_trimmed,
                    skip_special_tokens=True,
                    clean_up_tokenization_spaces=False,
                )
                out = Path(f"output_high/{file.name.removesuffix('.png')}.md")
                out.write_text(str(output_text))
