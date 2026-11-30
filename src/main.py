import sys
from pathlib import Path
from typing import Optional
from src.line_parser import parse_line
from src.pass1 import do_pass1
from src.pass2 import do_pass2


def run_assembler(src_file: Path, out_file: Optional[Path] = None) -> int:
    if not src_file.exists():
        print(f"Error: File not found: {src_file}", file=sys.stderr)
        return 1

    if out_file is None:
        out_file = src_file.with_suffix(".obj")

    raw_lines = src_file.read_text(encoding="utf-8").splitlines()
    parsed = [parse_line(line, i + 1) for i, line in enumerate(raw_lines)]
    p1 = do_pass1(parsed)
    p2 = do_pass2(p1)

    if p2.errors:
        print(f"Assembly failed for {src_file}:", file=sys.stderr)
        for e in p2.errors:
            print(f"  {e}", file=sys.stderr)
        return 1

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(p2.obj_text, encoding="utf-8")
    print(f"Wrote object code to {out_file}")
    print(p2.obj_text, end="")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python -m src.main <input.asm> [output.obj]", file=sys.stderr)
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else None
    sys.exit(run_assembler(inp, out))