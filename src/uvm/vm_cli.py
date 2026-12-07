"""Command-line interface of the interpreter."""
import argparse
import os
import sys

from uvm.dump import FORMAT_WORDS, FORMATS, build_dump, parse_range, save_dump
from uvm.errors import ConfigError, UvmError
from uvm.machine import DEFAULT_MEMORY_SIZE, Machine

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2


def build_parser():
    """Create the parser of the interpreter command line."""
    parser = argparse.ArgumentParser(
        prog="uvm vm", description="Интерпретатор учебной виртуальной машины")
    parser.add_argument(
        "--program", required=True, metavar="FILE",
        help="путь к бинарному файлу с ассемблированной программой")
    parser.add_argument(
        "--dump", required=True, metavar="FILE",
        help="путь к JSON-файлу с дампом памяти")
    parser.add_argument(
        "--range", required=True, metavar="START:END", dest="span",
        help="диапазон адресов дампа [START, END), например 0x100:0x140")
    parser.add_argument(
        "--format", choices=FORMATS, default=FORMAT_WORDS,
        help="элемент дампа: слово (words, по умолчанию) или байт (bytes)")
    parser.add_argument(
        "--memory-size", type=int, default=DEFAULT_MEMORY_SIZE,
        metavar="BYTES", help="размер памяти в байтах (по умолчанию 65536)")
    return parser


def check_program(path):
    """Check that the binary program exists and can be read."""
    if not os.path.isfile(path):
        raise ConfigError(f"файл программы '{path}' не найден")
    if not os.access(path, os.R_OK):
        raise ConfigError(f"нет доступа к файлу программы '{path}'")


def check_dump_path(path):
    """Check that the dump file can be created at ``path``."""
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
    check_program(args.program)
    check_dump_path(args.dump)
    if args.memory_size <= 0:
        raise ConfigError("размер памяти должен быть положительным")
    args.start, args.end = parse_range(args.span)
    return args


def run(args):
    """Execute the program and save the dump of the memory."""
    with open(args.program, "rb") as stream:
        machine = Machine(stream.read(), args.memory_size)
    count = machine.run()
    dump = build_dump(machine, args.start, args.end, args.format)
    save_dump(args.dump, dump)
    print(f"Выполнено команд: {count}")
    print(f"Дамп памяти [{args.start}, {args.end}) сохранён в {args.dump}")


def main(argv=None):
    """Entry point of the interpreter; return the exit code."""
    try:
        args = parse_args(argv)
        run(args)
    except ConfigError as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_USAGE
    except (UvmError, OSError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_OK
