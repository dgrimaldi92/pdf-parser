from loguru import logger


def main() -> None:
    import src.service

    logger.info("Hello from pdf-parser!")


if __name__ == "__main__":
    main()
