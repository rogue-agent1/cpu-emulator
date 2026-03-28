#!/usr/bin/env python3
"""cpu_emulator - 8-bit CPU emulator."""
import argparse, sys

# Instruction set (4-bit opcode + 4-bit operand)
# 0: NOP, 1: LDA imm, 2: ADD imm, 3: SUB imm, 4: STA addr
# 5: LDA addr, 6: JMP addr, 7: JZ addr, 8: OUT, 9: HLT
# A: AND imm, B: OR imm, C: XOR imm, D: NOT, E: SHL, F: SHR

class CPU:
    def __init__(self, mem_size=256):
        self.mem = [0]*mem_size; self.a = 0; self.pc = 0
        self.zero = True; self.running = True; self.output = []
        self.cycles = 0
    def load(self, program, offset=0):
        for i, byte in enumerate(program): self.mem[offset+i] = byte & 0xFF
    def step(self):
        if not self.running: return
        inst = self.mem[self.pc]; self.pc = (self.pc + 1) & 0xFF
        op = (inst >> 4) & 0xF; arg = inst & 0xF
        self.cycles += 1
        if op == 0: pass  # NOP
        elif op == 1: self.a = arg  # LDA imm
        elif op == 2: self.a = (self.a + arg) & 0xFF  # ADD
        elif op == 3: self.a = (self.a - arg) & 0xFF  # SUB
        elif op == 4: self.mem[arg] = self.a  # STA
        elif op == 5: self.a = self.mem[arg]  # LDA addr
        elif op == 6: self.pc = arg  # JMP
        elif op == 7:  # JZ
            if self.zero: self.pc = arg
        elif op == 8: self.output.append(self.a); print(f"  OUT: {self.a}")  # OUT
        elif op == 9: self.running = False  # HLT
        elif op == 0xA: self.a &= arg
        elif op == 0xB: self.a |= arg
        elif op == 0xC: self.a ^= arg
        elif op == 0xD: self.a = (~self.a) & 0xFF
        elif op == 0xE: self.a = (self.a << 1) & 0xFF
        elif op == 0xF: self.a = (self.a >> 1) & 0xFF
        self.zero = (self.a == 0)
    def run(self, max_cycles=10000):
        while self.running and self.cycles < max_cycles: self.step()
    def dump(self):
        print(f"A={self.a:02x} PC={self.pc:02x} Z={self.zero} Cycles={self.cycles}")
        print(f"Output: {self.output}")

def assemble(source):
    """Simple assembler."""
    mnemonics = {"NOP":0,"LDA":1,"ADD":2,"SUB":3,"STA":4,"LDM":5,
                 "JMP":6,"JZ":7,"OUT":8,"HLT":9,"AND":0xA,"OR":0xB,
                 "XOR":0xC,"NOT":0xD,"SHL":0xE,"SHR":0xF}
    program = []
    for line in source.strip().split("\n"):
        line = line.strip().split(";")[0].strip()
        if not line: continue
        parts = line.split()
        mnem = parts[0].upper()
        arg = int(parts[1]) if len(parts) > 1 else 0
        if mnem in mnemonics:
            program.append((mnemonics[mnem] << 4) | (arg & 0xF))
        elif mnem == "DB":
            program.append(arg & 0xFF)
    return program

def main():
    p = argparse.ArgumentParser(description="8-bit CPU emulator")
    p.add_argument("file", nargs="?")
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    cpu = CPU()
    if a.demo:
        # Count from 1 to 5
        src = """LDA 0
ADD 1
OUT
SUB 5
JZ 6
JMP 1
HLT"""
        program = assemble(src)
        print(f"Program: {[f'{b:02x}' for b in program]}")
        cpu.load(program)
        cpu.run()
        cpu.dump()
    elif a.file:
        if a.file.endswith(".asm"):
            with open(a.file) as f: program = assemble(f.read())
        else:
            with open(a.file, "rb") as f: program = list(f.read())
        cpu.load(program); cpu.run(); cpu.dump()
    else: p.print_help()

if __name__ == "__main__": main()
