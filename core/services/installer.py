import subprocess
from loguru import logger

def run_command(cmd):
    logger.info(f"Running: {cmd}")
    return subprocess.run(cmd, shell=True, check=True)
