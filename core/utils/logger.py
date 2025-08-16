from loguru import logger

def get_logger():
    logger.add("pipeline.log", rotation="5 MB")
    return logger
