from src.parse_validate_data.argument_parcer import ArgumentsParser
from src.parse_validate_data.json_filter_validation import (
    FilterValidateExtract
    )
from src.pacman.game import Game


def main():
    arguments_parser = ArgumentsParser()
    config_path = arguments_parser.run()
    config_loader = FilterValidateExtract(config_path)
    data = config_loader.process()
    for field in data:
        print(field)
    game = Game(data)
    game.run()






if __name__ == "__main__":
    main()
