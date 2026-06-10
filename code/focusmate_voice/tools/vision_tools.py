from pathlib import Path

import ollama


VISION_MODEL = "gemma4:12b"


def describe_screenshot(image_path: Path, instruction: str | None = None) -> str:
    if instruction is None:
        instruction = (
            "Analise esta captura de tela. "
            "Descreva de forma objetiva quais elementos interativos aparecem "
            "e qual seria o próximo clique mais provável para iniciar uma playlist de foco."
        )

    response = ollama.chat(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": instruction,
                "images": [str(image_path)],
            }
        ],
    )

    return response["message"]["content"]