import functools
import json
import yaml
from typing import Any, Callable, Dict, List, Optional, Union
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Result monad for error handling and function composition
class Result:
    def __init__(self, value: Any = None, error: Optional[Exception] = None):
        self.value = value
        self.error = error

    @property
    def is_success(self) -> bool:
        return self.error is None

    def bind(self, func: Callable) -> "Result":
        if not self.is_success:
            return self
        try:
            result = func(self.value)
            return Result(result) if not isinstance(result, Result) else result
        except Exception as e:
            return Result(error=e)

    def map(self, func: Callable) -> "Result":
        return self.bind(lambda x: Result(func(x)))

    def on_success(self, func: Callable) -> "Result":
        if self.is_success:
            func(self.value)
        return self

    def on_failure(self, func: Callable) -> "Result":
        if not self.is_success:
            func(self.error)
        return self


# Decorator for monadic error handling
def monadic(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Result:
        try:
            result = func(*args, **kwargs)
            return Result(result) if not isinstance(result, Result) else result
        except Exception as e:
            return Result(error=e)

    return wrapper


# Configuration loader
def load_config(file_path: str) -> Dict[str, Any]:
    with open(file_path, "r") as file:
        if file_path.endswith(".yaml") or file_path.endswith(".yml"):
            return yaml.safe_load(file)
        elif file_path.endswith(".json"):
            return json.load(file)
        else:
            raise ValueError("Unsupported file format. Use .yaml, .yml, or .json")


# Pipeline for declarative composition
class Pipeline:
    def __init__(self, steps: List[Callable]):
        self.steps = steps

    def execute(self, initial_value: Any) -> Result:
        result = Result(initial_value)
        for step in self.steps:
            result = result.bind(step)
        return result


# Example functions using the monadic approach
@monadic
def process_data(data: Dict[str, Any]) -> Dict[str, Any]:
    # Process the data
    return {"processed": data["input"] * 2}


@monadic
def validate_data(data: Dict[str, Any]) -> Dict[str, Any]:
    if "input" not in data:
        raise ValueError("Missing 'input' in data")
    return data


@monadic
def enrich_data(data: Dict[str, Any]) -> Dict[str, Any]:
    data["enriched"] = True
    return data


class Processor:
    def __init__(self, config_path: str):
        self.config = load_config(config_path)
        self.pipeline = Pipeline([validate_data, process_data, enrich_data])

    def run(self, input_data: Dict[str, Any]) -> Result:
        return (
            Result(input_data)
            .bind(lambda d: self.add_config_data(d))
            .bind(self.pipeline.execute)
            .on_success(lambda r: logger.info(f"Processing successful: {r}"))
            .on_failure(lambda e: logger.error(f"Processing failed: {e}"))
            .bind(self.post_process)
        )

    @monadic
    def add_config_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return {**data, **self.config.get("additional_data", {})}

    @monadic
    def post_process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if self.config.get("post_process", False):
            data["post_processed"] = True
        return data


# Factory for creating processors based on configuration
class ProcessorFactory:
    @staticmethod
    def create_processor(config_path: str) -> Processor:
        config = load_config(config_path)
        processor_type = config.get("processor_type", "default")

        if processor_type == "default":
            return Processor(config_path)
        elif processor_type == "advanced":
            return AdvancedProcessor(config_path)
        else:
            raise ValueError(f"Unknown processor type: {processor_type}")


# Advanced processor with additional steps
class AdvancedProcessor(Processor):
    def __init__(self, config_path: str):
        super().__init__(config_path)
        self.pipeline = Pipeline(
            [validate_data, process_data, enrich_data, self.advanced_processing]
        )

    @monadic
    def advanced_processing(self, data: Dict[str, Any]) -> Dict[str, Any]:
        data["advanced"] = data.get("processed", 0) * 3
        return data


# Utility functions
def retry(max_attempts: int = 3):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < max_attempts:
                result = func(*args, **kwargs)
                if result.is_success:
                    return result
                attempts += 1
                logger.warning(f"Attempt {attempts} failed. Retrying...")
            return result  # Return the last failed result if all attempts fail

        return wrapper

    return decorator


@retry(max_attempts=3)
@monadic
def fetch_external_data(url: str) -> Dict[str, Any]:
    # Simulating an external API call that might fail
    import random

    if random.random() < 0.5:
        raise ConnectionError("Failed to connect to external service")
    return {"external_data": "some data"}


if __name__ == "__main__":
    try:
        # Load main configuration
        main_config = load_config("config.yaml")

        # Create processor based on configuration
        processor = ProcessorFactory.create_processor(main_config["processor_config"])

        # Prepare input data
        input_data = {"input": 21}

        # Fetch external data (with retry)
        external_data_result = fetch_external_data(main_config["external_api_url"])

        # Combine input data with external data and process
        final_result = external_data_result.bind(
            lambda ext: {**input_data, **ext}
        ).bind(processor.run)

        # Handle the final result
        final_result.on_success(lambda r: print(f"Final result: {r}"))
        final_result.on_failure(lambda e: print(f"Processing failed: {e}"))

        # Demonstrate pipeline flexibility
        custom_pipeline = Pipeline(
            [validate_data, lambda d: {**d, "custom": True}, process_data, enrich_data]
        )

        custom_result = custom_pipeline.execute(input_data)
        custom_result.on_success(lambda r: print(f"Custom pipeline result: {r}"))
        custom_result.on_failure(lambda e: print(f"Custom pipeline failed: {e}"))

        # Demonstrate error handling
        error_result = Result({"input": "invalid"}).bind(process_data)
        error_result.on_failure(lambda e: print(f"Expected error occurred: {e}"))

        # Showcase the retry decorator
        retry_result = fetch_external_data("http://example.com/api")
        retry_result.on_success(lambda r: print(f"Retry successful: {r}"))
        retry_result.on_failure(
            lambda e: print(f"Retry failed after multiple attempts: {e}")
        )

    except Exception as e:
        logger.exception(f"An unexpected error occurred: {e}")

    finally:
        logger.info("Program execution completed")
