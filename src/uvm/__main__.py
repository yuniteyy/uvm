"""Entry point: ``python -m uvm asm|vm ...``."""
import sys

from uvm import asm_cli, vm_cli

COMMANDS = {"asm": asm_cli.main, "vm": vm_cli.main}
EXIT_USAGE = 2


def main(argv):
    """Run the tool named by the first argument."""
    if not argv or argv[0] not in COMMANDS:
        names = "|".join(COMMANDS)
        print(f"использование: python -m uvm {{{names}}} ...",
              file=sys.stderr)
        return EXIT_USAGE
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
