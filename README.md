# Two-Pass SIC Assembler

A Python implementation of a two-pass assembler for the Standard SIC (Simplified Instructional Computer) architecture. It parses SIC assembly source files (`.asm`), builds the symbol table (`SYMTAB`) in Pass 1, generates machine code and object records (`H`, `T`, `E`) in Pass 2, and reports syntax or symbol errors.

## Project Structure

```text
241005999_SIC-main/
├── src/
│   ├── main.py          # CLI entry point and assembler runner
│   ├── line_parser.py   # Assembly source line tokenizer/parser
│   ├── pass1.py         # Pass 1: location counter and SYMTAB generation
│   └── pass2.py         # Pass 2: opcode translation and object code generation
├── test/                # Sample SIC assembly test cases (.asm)
├── screenshot/          # Execution screenshots (run1.png - run4.png)
└── README.md
```

## How to Run

From the root directory of the repository, run:

```bash
python -m src.main <input.asm> [output.obj]
```

### Examples

```bash
# Assemble a valid SIC source file (outputs .obj in the same directory)
python -m src.main test/sample1.asm

# Assemble indexed addressing and reserve directives test cases
python -m src.main test/test/sample2_indexed.asm
python -m src.main test/test/sample3_reserves.asm

# Run error-handling test case
python -m src.main test/bad_sample.asm
```

## Output & Screenshots

- Valid `.asm` files generate a `.obj` file containing Header (`H^`), Text (`T^`), and End (`E^`) records.
- Invalid `.asm` files print line-by-line assembly error messages to `stderr` without generating an object file.
- Execution screenshots are available in the `screenshot/` folder (`run1.png` through `run4.png`).
