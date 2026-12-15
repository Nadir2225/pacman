from argparse import ArgumentParser
from pathlib import Path


class ArgumentsParser:
    def __init__(self):
        self.parser = ArgumentParser(
            "pacman",
            "pacman.py config.json",
            "pacman game"
            )
        self.parser.add_argument("config")

    def run(self) -> Path:
        arguments = self.parser.parse_args()
        config_path = Path(arguments.config)
        return config_path
