from core.utils.logger import get_logger
from core.services.installer import run_command
from core.services.retry_logic import retry
from tqdm import tqdm

logger = get_logger()


class PipelineManager:
    def __init__(self):
        self.steps = ["echo 'Step 1'", "echo 'Step 2'"]

    @retry(max_attempts=3, delay=2)
    def run_step(self, cmd):
        run_command(cmd)

    def run(self):
        for cmd in tqdm(self.steps, desc="Pipeline Steps"):
            self.run_step(cmd)
            logger.info(f"Completed: {cmd}")
