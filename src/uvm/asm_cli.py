"""Command-line interface of the assembler."""
import argparse
import os
import sys

from uvm.assembler import assemble
from uvm.errors import ConfigError, UvmError
from uvm.formatting import format_bytes, format_fields
from uvm.isa import encode, encode_program

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2
ENCODING = "utf-8"


def build_parser():
    """Create the parser of the assembler command line."""
    parser = argparse.ArgumentParser(
        prog="uvm asm", description="Ассемблер учебной виртуальной машины")
    parser.add_argument(
        "--source", required=True, metavar="FILE",
        help="путь к исходному файлу с текстом программы")
    parser.add_argument(
        "--output", required=True, metavar="FILE",
        help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test", action="store_true",
        help="режим тестирования: вывести байты каждой команды")
    parser.add_argument(
        "--show-fields", action="store_true",
        help="вывести внутреннее представление: поля и их значения")
    return parser


def check_source(path):
    """Check that the source file exists and can be read."""
    if not os.path.isfile(path):
        raise ConfigError(f"исходный файл '{path}' не найден")
    if not os.access(path, os.R_OK):
        raise ConfigError(f"нет доступа к исходному файлу '{path}'")


def check_output(path):
    """Check that the binary result can be created at ``path``."""
    if os.path.isdir(path):
        raise ConfigError(f"'{path}' является каталогом")
    folder = os.path.dirname(path) or os.curdir
    if not os.path.isdir(folder):
        raise ConfigError(f"каталог '{folder}' не существует")
    if not os.access(folder, os.W_OK):
        raise ConfigError(f"нет доступа на запись в каталог '{folder}'")


def parse_args(argv):
    """Parse and check the command line; return the namespace."""
    args = build_parser().parse_args(argv)
    check_source(args.source)
    check_output(args.output)
    return args


def run(args):
    """Assemble the source file according to the parameters."""
    with open(args.source, encoding=ENCODING) as stream:
        program = assemble(stream.read())
    if args.show_fields:
        for instruction in program:
            print(format_fields(instruction))
    if args.test:
        for instruction in program:
            print(format_bytes(encode(instruction)))
    data = encode_program(program)
    with open(args.output, "wb") as stream:
        stream.write(data)
    print(f"Размер двоичного файла: {len(data)} байт")


def main(argv=None):
    """Entry point of the assembler; return the exit code."""
    try:
        args = parse_args(argv)
    except ConfigError as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_USAGE
    try:
        run(args)
    except (UvmError, OSError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_OK
