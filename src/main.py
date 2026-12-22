import argparse
import sys

from interpreter import Interpreter, NgapakError


def main():
    argument_parser = argparse.ArgumentParser(
        prog="ngapak",
        description="Jalankna program nganggo basa NGAPAK.",
    )
    argument_parser.add_argument("file", help="berkas program .ngp")
    arguments = argument_parser.parse_args()

    try:
        with open(arguments.file, encoding="utf-8") as program_file:
            Interpreter().run(program_file.read())
    except OSError as error:
        argument_parser.error(f"Ora bisa maca {arguments.file}: {error}")
    except NgapakError as error:
        print(f"NGAPAK Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
