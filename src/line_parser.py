from dataclasses import dataclass


@dataclass
class ParsedLine:
    line_num: int
    label: str
    opcode: str
    operand: str
    indexed: bool
    skip: bool


def parse_line(raw_line: str, line_num: int) -> ParsedLine:
    line = raw_line.rstrip("\r\n")
    stripped = line.strip()

    if not stripped or stripped.startswith("."):
        return ParsedLine(line_num, "", "", "", False, True)

    # Cut off inline comments starting with '.' outside quotes
    in_quotes = False
    clean_chars = []
    for ch in line:
        if ch == "'":
            in_quotes = not in_quotes
        if ch == "." and not in_quotes:
            break
        clean_chars.append(ch)

    clean_line = "".join(clean_chars)
    if not clean_line.strip():
        return ParsedLine(line_num, "", "", "", False, True)

    starts_with_space = clean_line[0].isspace()
    parts = clean_line.strip().split(None, 2)

    if starts_with_space:
        label = ""
        opcode = parts[0].upper() if len(parts) >= 1 else ""
        operand = parts[1].strip() if len(parts) >= 2 else ""
        if len(parts) == 3:
            operand = f"{parts[1]} {parts[2]}".strip()
    else:
        label = parts[0]
        opcode = parts[1].upper() if len(parts) >= 2 else ""
        operand = parts[2].strip() if len(parts) >= 3 else ""

    # Keep spaces inside C'...' or X'...', remove spaces elsewhere
    is_quoted_const = len(operand) >= 2 and operand[1] == "'" and operand[0].upper() in ("C", "X")
    if not is_quoted_const:
        operand = operand.replace(" ", "")

    indexed = False
    if operand.upper().endswith(",X"):
        indexed = True
        operand = operand[:-2]

    return ParsedLine(line_num, label, opcode, operand, indexed, False)
