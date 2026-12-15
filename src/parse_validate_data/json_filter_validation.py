from pathlib import Path
import json
from src.parse_validate_data.data_container import Data


class FilterValidateExtract:
    def __init__(self, path: Path):
        self.path = path

    def _filter(self) -> str | None:
        """Strip the comment lines ('#' and '//') the config file may hold."""
        try:
            text = ""
            with self.path.open('r', encoding='utf-8') as config_file:
                for line in config_file:
                    line = line.strip()
                    if line.startswith(('#', '//')):
                        pass
                    else:
                        text += line
            return text
        except FileNotFoundError:
            print(f"Error: {self.path.name} does not exit")

        except PermissionError:
            print(f"Error: you do not have the permission to read {self.path.name}")


    def _validate(self, text: str | None) -> dict:
        config_fields = {}
        try:
            config_fields = json.loads(text)
        except json.JSONDecodeError:
            print("Error: the config file is not valid json")
        return config_fields


    def process(self) -> Data:
        text = self._filter()
        config_fields = self._validate(text)
        data = Data(**config_fields)
        return data
