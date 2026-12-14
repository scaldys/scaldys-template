"""Data export: serialise example data to a JSON file (reference implementation)."""

import json
import logging
from pathlib import Path

__all__ = ["export_data"]


logger = logging.getLogger(__name__)


def export_data(config_file_path: Path, output_dir_path: Path, num_values: int) -> None:
    """
    Exports generated data to a JSON file.

    Parameters
    ----------
    config_file_path : Path
        The path to the configuration file (currently unused, reserved for future use).
    output_dir_path : Path
        The directory where the JSON file will be saved.
        The directory will be created if it does not exist.
    num_values : int
        The number of key-value pairs to generate in the dictionary.

    Raises
    ------
    OSError
        If an error occurs during directory creation or file writing, the exception is logged and re-raised.


    """

    # implement data export logic here
    file_name = "data.json"

    try:
        config_file_path = config_file_path.resolve()
        logger.debug("Configuration file: %s", config_file_path)

        # Ensure the parent directory exists
        output_dir_path = output_dir_path.resolve()
        output_dir_path.mkdir(parents=True, exist_ok=True)
        file_path = output_dir_path / file_name
        logger.debug("Output file: %s", file_path)

        data = {f"key_{n}": n * 2 for n in range(num_values)}

        # Write dictionary to file in JSON format
        with file_path.open("w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=4, ensure_ascii=False)

        logger.info("Data successfully exported to %s", file_path)
    except OSError as e:
        logger.error("Failed to export data to %s: %s", file_name, e)
        raise
