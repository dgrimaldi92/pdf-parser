from loguru import logger


def main() -> None:
    # import src.qwen.service
    # import src.openGVL.service
    # import src.varco.service
    import src.GLM.service

    logger.info("Hello from pdf-parser!")


if __name__ == "__main__":
    main()
