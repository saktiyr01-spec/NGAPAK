import argparse
import sys

from interpreter import Interpreter, NgapakRuntimeError
from lexer import NgapakSyntaxError


def main():
    argument_parser = argparse.ArgumentParser(description="NGAPAK v0.3 interpreter")
    argument_parser.add_argument("program", nargs="?", help="Path to a .ngp program")
    argument_parser.add_argument(
        "--max-steps", type=int, default=100_000, help="Maximum executed statements (default: 100000)"
    )
    args = argument_parser.parse_args()
    if not args.program:
        argument_parser.print_help()
        return 0
    try:
        with open(args.program, encoding="utf-8") as program:
            Interpreter(max_steps=args.max_steps).run(program.read())
    except (NgapakSyntaxError, NgapakRuntimeError, OSError, ValueError, EOFError) as error:
        print(f"NGAPAK Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
