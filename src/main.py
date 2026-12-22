
import sys
import re

class Ngapak:
    def __init__(self):
        self.variables = {}

    def run(self, source):
        lines = source.splitlines()

        for line in lines:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if line.startswith("omong(") and line.endswith(")"):
                value = line[6:-1].strip()
                self.print_value(value)

            elif "=" in line:
                name, value = line.split("=", 1)
                self.variables[name.strip()] = self.evaluate(value.strip())

            else:
                print(f"NGAPAK Error: Perintah ora dikenal: {line}")

    def evaluate(self, value):
        value = value.strip()

        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]

        if value.isdigit():
            return int(value)

        if value in self.variables:
            return self.variables[value]

        return value

    def print_value(self, value):
        result = self.evaluate(value)
        print(result)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("NGAPAK Interpreter")
        print("Cara pakai: python main.py file.ngp")
    else:
        with open(sys.argv[1], encoding="utf-8") as file:
            Ngapak().run(file.read()) 
