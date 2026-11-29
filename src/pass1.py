from dataclasses import dataclass
from typing import Dict, List, Optional
from src.line_parser import ParsedLine
from src.optab import OPTAB


@dataclass
class Row:
    line_num: int
    addr: int
    label: str
    opcode: str
    operand: str
    indexed: bool
    size: int


@dataclass
class Pass1Output:
    prog_name: str
    start_addr: int
    entry_addr: int
    prog_len: int
    symtab: Dict[str, int]
    rows: List[Row]
    errors: List[str]


def parse_byte_val(operand: str) -> tuple[Optional[bytes], Optional[str]]:
    if len(operand) < 4 or operand[1] != "'" or not operand.endswith("'"):
        return None, f"Invalid BYTE operand '{operand}'."
    kind = operand[0].upper()
    content = operand[2:-1]
    if kind == "C":
        try:
            return content.encode("ascii"), None
        except UnicodeEncodeError:
            return None, f"Non-ASCII character in '{operand}'."
    if kind == "X":
        if len(content) == 0 or len(content) % 2 != 0:
            return None, f"Hex constant '{operand}' must have an even number of digits."
        try:
            return bytes.fromhex(content), None
        except ValueError:
            return None, f"Invalid hex digits in '{operand}'."
    return None, f"Unknown BYTE type '{kind}'."


def do_pass1(parsed_lines: List[ParsedLine]) -> Pass1Output:
    symtab: Dict[str, int] = {}
    rows: List[Row] = []
    errors: List[str] = []

    prog_name = ""
    start_addr = 0
    entry_addr: Optional[int] = None
    locctr = 0
    active = [p for p in parsed_lines if not p.skip]

    for i, p in enumerate(active):
        op = p.opcode

        if op == "START":
            prog_name = p.label
            if p.operand:
                try:
                    val = int(p.operand, 16)
                    if 0 <= val <= 0x7FFF:
                        locctr = val
                        start_addr = val
                    else:
                        errors.append(f"Line {p.line_num}: START address out of range.")
                except ValueError:
                    errors.append(f"Line {p.line_num}: Bad hex START address '{p.operand}'.")
            rows.append(Row(p.line_num, locctr, p.label, op, p.operand, False, 0))
            continue

        if i == 0 and op != "START":
            locctr = 0
            start_addr = 0

        if op == "END":
            if p.operand and p.operand in symtab:
                entry_addr = symtab[p.operand]
            elif p.operand:
                try:
                    entry_addr = int(p.operand, 16)
                except ValueError:
                    entry_addr = start_addr
            else:
                entry_addr = start_addr
            rows.append(Row(p.line_num, locctr, p.label, op, p.operand, False, 0))
            break

        curr_addr = locctr

        if p.label:
            if p.label in symtab:
                errors.append(f"Line {p.line_num}: Duplicate label '{p.label}'.")
            else:
                symtab[p.label] = curr_addr

        step = 0
        if op in OPTAB:
            _, step = OPTAB[op]
        elif op == "WORD":
            step = 3
            try:
                num = int(p.operand, 10)
                if num < -0x800000 or num > 0xFFFFFF:
                    errors.append(f"Line {p.line_num}: WORD value out of 3-byte range.")
            except ValueError:
                errors.append(f"Line {p.line_num}: Invalid WORD value '{p.operand}'.")
        elif op == "RESW":
            try:
                cnt = int(p.operand, 10)
                step = 3 * cnt if cnt >= 0 else 0
                if cnt < 0:
                    errors.append(f"Line {p.line_num}: RESW cannot be negative.")
            except ValueError:
                errors.append(f"Line {p.line_num}: Invalid RESW count '{p.operand}'.")
        elif op == "RESB":
            try:
                cnt = int(p.operand, 10)
                step = cnt if cnt >= 0 else 0
                if cnt < 0:
                    errors.append(f"Line {p.line_num}: RESB cannot be negative.")
            except ValueError:
                errors.append(f"Line {p.line_num}: Invalid RESB count '{p.operand}'.")
        elif op == "BYTE":
            data, err = parse_byte_val(p.operand)
            if err:
                errors.append(f"Line {p.line_num}: {err}")
            elif data is not None:
                step = len(data)
        else:
            errors.append(f"Line {p.line_num}: Unknown opcode or directive '{op}'.")

        rows.append(Row(p.line_num, curr_addr, p.label, op, p.operand, p.indexed, step))
        locctr += step
        if locctr > 0x8000:
            errors.append(f"Line {p.line_num}: Address exceeded SIC memory limit 7FFF.")

    if entry_addr is None:
        entry_addr = start_addr

    prog_len = max(0, locctr - start_addr)
    return Pass1Output(prog_name, start_addr, entry_addr, prog_len, symtab, rows, errors)
