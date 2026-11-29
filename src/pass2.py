from dataclasses import dataclass
from typing import List, Optional
from src.optab import OPTAB, REGISTERS
from src.pass1 import Pass1Output, parse_byte_val


@dataclass
class Chunk:
    addr: int
    hex_str: str
    nbytes: int


@dataclass
class Pass2Output:
    obj_text: str
    errors: List[str]


def do_pass2(p1: Pass1Output) -> Pass2Output:
    errors = list(p1.errors)
    chunks: List[Chunk] = []

    for r in p1.rows:
        op = r.opcode
        if op in ("START", "END", "RESB", "RESW", ""):
            continue

        if op == "CLEAR":
            reg = r.operand.upper()
            if reg not in REGISTERS:
                errors.append(f"Line {r.line_num}: Invalid register '{r.operand}'.")
                continue
            chunks.append(Chunk(r.addr, f"B4{REGISTERS[reg]:X}0", 2))
            continue

        if op in OPTAB:
            op_hex, _ = OPTAB[op]
            op_int = int(op_hex, 16)

            if op == "RSUB" and r.operand == "":
                chunks.append(Chunk(r.addr, "4C0000", 3))
                continue

            if not r.operand:
                errors.append(f"Line {r.line_num}: Missing operand for {op}.")
                continue

            if r.operand not in p1.symtab:
                errors.append(f"Line {r.line_num}: Undefined symbol '{r.operand}'.")
                continue

            addr_val = p1.symtab[r.operand]
            if addr_val < 0 or addr_val > 0x7FFF:
                errors.append(f"Line {r.line_num}: Address for '{r.operand}' out of 15-bit range.")
                continue

            x_flag = 1 if r.indexed else 0
            word = (op_int << 16) | (x_flag << 15) | (addr_val & 0x7FFF)
            chunks.append(Chunk(r.addr, f"{word:06X}", 3))
            continue

        if op == "WORD":
            try:
                val = int(r.operand, 10)
                chunks.append(Chunk(r.addr, f"{(val & 0xFFFFFF):06X}", 3))
            except ValueError:
                errors.append(f"Line {r.line_num}: Invalid WORD '{r.operand}'.")
            continue

        if op == "BYTE":
            data, err = parse_byte_val(r.operand)
            if err or data is None:
                errors.append(f"Line {r.line_num}: {err or 'Bad BYTE constant.'}")
                continue
            chunks.append(Chunk(r.addr, data.hex().upper(), len(data)))
            continue

    if errors:
        return Pass2Output("", errors)

    name_field = f"{p1.prog_name[:6]:<6}"
    h_rec = f"H^{name_field}^{p1.start_addr:06X}^{p1.prog_len:06X}"

    t_recs: List[str] = []
    t_start: Optional[int] = None
    t_len = 0
    t_items: List[str] = []
    next_expected: Optional[int] = None

    def flush() -> None:
        nonlocal t_start, t_len, t_items, next_expected
        if t_start is not None and t_items:
            t_recs.append(f"T^{t_start:06X}^{t_len:02X}^{'^'.join(t_items)}")
        t_start = None
        t_len = 0
        t_items = []
        next_expected = None

    for c in chunks:
        gap = next_expected is not None and c.addr != next_expected
        over_30 = (t_len + c.nbytes) > 30
        if t_start is not None and (gap or over_30):
            flush()
        if t_start is None:
            t_start = c.addr
        t_items.append(c.hex_str)
        t_len += c.nbytes
        next_expected = c.addr + c.nbytes

    flush()
    e_rec = f"E^{p1.entry_addr:06X}"

    lines = [h_rec] + t_recs + [e_rec]
    return Pass2Output("\n".join(lines) + "\n", [])
