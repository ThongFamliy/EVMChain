"""
Solana Virtual Machine (SVM) Implementation
Supports eBPF-like runtime and Solana program execution model
"""

import json
import hashlib
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import IntEnum

class SVMInstruction(IntEnum):
    """SVM eBPF-like instruction set"""
    # ALU instructions
    ADD = 0x07
    SUB = 0x17
    MUL = 0x27
    DIV = 0x37
    OR = 0x47
    AND = 0x57
    LSH = 0x67  # Left shift
    RSH = 0x77  # Right shift
    NEG = 0x87
    MOD = 0x97
    XOR = 0xa7
    MOV = 0xb7  # Move
    ARSH = 0xc7 # Arithmetic right shift
    
    # Load/Store instructions
    LDXW = 0x61   # Load word from memory
    LDXH = 0x69   # Load half word
    LDXB = 0x71   # Load byte
    LDXDW = 0x79  # Load double word
    
    STW = 0x62    # Store word
    STH = 0x6a    # Store half word
    STB = 0x72    # Store byte
    STDW = 0x7a   # Store double word
    
    # Branch instructions
    JA = 0x05     # Jump always
    JEQ = 0x15    # Jump if equal
    JGT = 0x25    # Jump if greater than
    JGE = 0x35    # Jump if greater than or equal
    JSET = 0x45   # Jump if bit set
    JNE = 0x55    # Jump if not equal
    JSGT = 0x65   # Jump if signed greater than
    JSGE = 0x75   # Jump if signed greater than or equal
    
    # Function calls
    CALL = 0x85   # Function call
    EXIT = 0x95   # Exit program

@dataclass
class BPFInstruction:
    """SVM instruction representation"""
    opcode: int
    dst_reg: int
    src_reg: int
    offset: int
    immediate: int

@dataclass 
class SVMAccountInfo:
    """Account information for SVM"""
    key: str
    lamports: int
    data: bytearray
    owner: str
    executable: bool
    rent_epoch: int

@dataclass
class SVMContext:
    """SVM execution context"""
    program_id: str
    accounts: List[SVMAccountInfo]
    instruction_data: bytes
    clock_sysvar: Dict[str, int]

class SVMRuntime:
    """Solana Virtual Machine runtime"""
    
    def __init__(self):
        self.programs: Dict[str, bytes] = {}
        self.accounts: Dict[str, SVMAccountInfo] = {}
        self.system_programs = {
            'System': 'System1111111111111111111111111111111111111',
            'Token': 'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA',
            'AssociatedToken': 'ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL'
        }
        
    def create_account(self, address: str, lamports: int = 0, data: bytes = b'', owner: str = None) -> SVMAccountInfo:
        """Create a new account"""
        if owner is None:
            owner = self.system_programs['System']
            
        account = SVMAccountInfo(
            key=address,
            lamports=lamports,
            data=bytearray(data),
            owner=owner,
            executable=False,
            rent_epoch=0
        )
        self.accounts[address] = account
        return account
    
    def deploy_program(self, program_id: str, bytecode: bytes) -> bool:
        """Deploy a program to SVM"""
        self.programs[program_id] = bytecode
        
        # Create executable account
        account = self.create_account(program_id, 0, bytecode, self.system_programs['System'])
        account.executable = True
        
        return True
    
    def execute_program(self, program_id: str, context: SVMContext) -> Tuple[bool, str]:
        """Execute a Solana program"""
        if program_id not in self.programs:
            return False, f"Program {program_id} not found"
        
        # Get program bytecode
        bytecode = self.programs[program_id]
        
        # Initialize VM state
        registers = [0] * 11  # r0-r10
        stack = []
        pc = 0  # Program counter
        
        # Set up context in registers
        registers[1] = len(context.accounts)  # Number of accounts
        registers[2] = len(context.instruction_data)  # Instruction data length
        
        try:
            while pc < len(bytecode):
                # Parse instruction (simplified eBPF format)
                if pc + 8 > len(bytecode):
                    break
                    
                instruction_bytes = bytecode[pc:pc+8]
                instruction = self._parse_instruction(instruction_bytes)
                
                # Execute instruction
                pc = self._execute_instruction(instruction, registers, stack, context, pc)
                
                if pc == -1:  # Exit
                    break
                    
        except Exception as e:
            return False, f"Runtime error: {e}"
        
        return True, "Program executed successfully"
    
    def _parse_instruction(self, bytes_data: bytes) -> BPFInstruction:
        """Parse instruction from bytes"""
        if len(bytes_data) < 8:
            raise ValueError("Invalid instruction length")
        
        opcode = bytes_data[0]
        dst_reg = (bytes_data[1] & 0xF0) >> 4
        src_reg = bytes_data[1] & 0x0F
        offset = int.from_bytes(bytes_data[2:4], byteorder='little', signed=True)
        immediate = int.from_bytes(bytes_data[4:8], byteorder='little', signed=True)
        
        return BPFInstruction(opcode, dst_reg, src_reg, offset, immediate)
    
    def _execute_instruction(self, instr: BPFInstruction, registers: List[int], stack: List[int], context: SVMContext, pc: int) -> int:
        """Execute a single instruction"""
        next_pc = pc + 8
        
        if instr.opcode == SVMInstruction.MOV:
            if instr.src_reg == 0:  # Immediate mode
                registers[instr.dst_reg] = instr.immediate
            else:  # Register mode
                registers[instr.dst_reg] = registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.ADD:
            if instr.src_reg == 0:  # Immediate mode
                registers[instr.dst_reg] += instr.immediate
            else:  # Register mode
                registers[instr.dst_reg] += registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.SUB:
            if instr.src_reg == 0:
                registers[instr.dst_reg] -= instr.immediate
            else:
                registers[instr.dst_reg] -= registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.MUL:
            if instr.src_reg == 0:
                registers[instr.dst_reg] *= instr.immediate
            else:
                registers[instr.dst_reg] *= registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.DIV:
            divisor = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            if divisor != 0:
                registers[instr.dst_reg] //= divisor
            else:
                raise RuntimeError("Division by zero")
                
        elif instr.opcode == SVMInstruction.OR:
            if instr.src_reg == 0:
                registers[instr.dst_reg] |= instr.immediate
            else:
                registers[instr.dst_reg] |= registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.AND:
            if instr.src_reg == 0:
                registers[instr.dst_reg] &= instr.immediate
            else:
                registers[instr.dst_reg] &= registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.XOR:
            if instr.src_reg == 0:
                registers[instr.dst_reg] ^= instr.immediate
            else:
                registers[instr.dst_reg] ^= registers[instr.src_reg]
                
        elif instr.opcode == SVMInstruction.LSH:
            shift = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            registers[instr.dst_reg] <<= shift
            
        elif instr.opcode == SVMInstruction.RSH:
            shift = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            registers[instr.dst_reg] >>= shift
            
        elif instr.opcode == SVMInstruction.JA:
            next_pc = pc + instr.offset * 8
            
        elif instr.opcode == SVMInstruction.JEQ:
            cmp_val = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            if registers[instr.dst_reg] == cmp_val:
                next_pc = pc + instr.offset * 8
                
        elif instr.opcode == SVMInstruction.JGT:
            cmp_val = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            if registers[instr.dst_reg] > cmp_val:
                next_pc = pc + instr.offset * 8
                
        elif instr.opcode == SVMInstruction.JGE:
            cmp_val = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            if registers[instr.dst_reg] >= cmp_val:
                next_pc = pc + instr.offset * 8
                
        elif instr.opcode == SVMInstruction.JNE:
            cmp_val = instr.immediate if instr.src_reg == 0 else registers[instr.src_reg]
            if registers[instr.dst_reg] != cmp_val:
                next_pc = pc + instr.offset * 8
                
        elif instr.opcode == SVMInstruction.CALL:
            # Handle system calls
            self._handle_syscall(instr.immediate, registers, context)
            
        elif instr.opcode == SVMInstruction.EXIT:
            return -1  # Signal exit
            
        # Ensure registers stay within 64-bit bounds
        for i in range(len(registers)):
            registers[i] &= 0xFFFFFFFFFFFFFFFF
            
        return next_pc
    
    def _handle_syscall(self, syscall_id: int, registers: List[int], context: SVMContext):
        """Handle system calls"""
        if syscall_id == 1:  # sol_log_64
            # Log a 64-bit value (simplified)
            value = registers[1]
            print(f"SVM Log: {value}")
            
        elif syscall_id == 2:  # sol_memcpy
            # Memory copy (simplified)
            pass
            
        elif syscall_id == 3:  # sol_memset
            # Memory set (simplified)
            pass
            
        elif syscall_id == 4:  # sol_invoke_signed
            # Cross-program invocation (simplified)
            pass
    
    def create_token_mint(self, mint_authority: str, decimals: int) -> str:
        """Create a new token mint (simplified)"""
        mint_address = hashlib.sha256(f"mint_{mint_authority}_{decimals}".encode()).hexdigest()[:32]
        
        # Create mint account
        mint_data = {
            'mint_authority': mint_authority,
            'supply': 0,
            'decimals': decimals,
            'is_initialized': True
        }
        
        self.create_account(mint_address, 0, json.dumps(mint_data).encode(), self.system_programs['Token'])
        return mint_address
    
    def create_token_account(self, mint: str, owner: str) -> str:
        """Create a token account for holding tokens"""
        account_address = hashlib.sha256(f"token_{mint}_{owner}".encode()).hexdigest()[:32]
        
        token_data = {
            'mint': mint,
            'owner': owner,
            'amount': 0,
            'delegate': None,
            'state': 'initialized'
        }
        
        self.create_account(account_address, 0, json.dumps(token_data).encode(), self.system_programs['Token'])
        return account_address
    
    def transfer_sol(self, from_account: str, to_account: str, lamports: int) -> bool:
        """Transfer SOL between accounts"""
        if from_account not in self.accounts or to_account not in self.accounts:
            return False
            
        from_acc = self.accounts[from_account]
        to_acc = self.accounts[to_account]
        
        if from_acc.lamports < lamports:
            return False
            
        from_acc.lamports -= lamports
        to_acc.lamports += lamports
        
        return True
    
    def get_account_info(self, address: str) -> Optional[SVMAccountInfo]:
        """Get account information"""
        return self.accounts.get(address)

# Sample Solana program bytecode generator
class SVMProgramBuilder:
    """Helper to build SVM program bytecode"""
    
    def __init__(self):
        self.instructions = []
    
    def mov_immediate(self, dst_reg: int, value: int):
        """Move immediate value to register"""
        instr = BPFInstruction(
            opcode=SVMInstruction.MOV,
            dst_reg=dst_reg,
            src_reg=0,
            offset=0,
            immediate=value
        )
        self.instructions.append(instr)
        return self
    
    def add_immediate(self, dst_reg: int, value: int):
        """Add immediate value to register"""
        instr = BPFInstruction(
            opcode=SVMInstruction.ADD,
            dst_reg=dst_reg,
            src_reg=0,
            offset=0,
            immediate=value
        )
        self.instructions.append(instr)
        return self
    
    def exit_program(self):
        """Exit the program"""
        instr = BPFInstruction(
            opcode=SVMInstruction.EXIT,
            dst_reg=0,
            src_reg=0,
            offset=0,
            immediate=0
        )
        self.instructions.append(instr)
        return self
    
    def build(self) -> bytes:
        """Build bytecode from instructions"""
        bytecode = bytearray()
        
        for instr in self.instructions:
            # Pack instruction into 8 bytes
            instr_bytes = bytearray(8)
            instr_bytes[0] = instr.opcode
            instr_bytes[1] = (instr.dst_reg << 4) | instr.src_reg
            instr_bytes[2:4] = instr.offset.to_bytes(2, byteorder='little', signed=True)
            instr_bytes[4:8] = instr.immediate.to_bytes(4, byteorder='little', signed=True)
            
            bytecode.extend(instr_bytes)
        
        return bytes(bytecode)