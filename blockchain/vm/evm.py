"""
Ethereum Virtual Machine (EVM) Implementation
Supports EVM opcodes, gas system, and smart contract execution
"""

import hashlib
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import IntEnum

class EVMOpcode(IntEnum):
    """EVM Opcodes"""
    # Arithmetic
    ADD = 0x01
    MUL = 0x02
    SUB = 0x03
    DIV = 0x04
    MOD = 0x06
    
    # Comparison & Bitwise
    LT = 0x10
    GT = 0x11
    EQ = 0x14
    AND = 0x16
    OR = 0x17
    XOR = 0x18
    NOT = 0x19
    
    # SHA3
    SHA3 = 0x20
    
    # Environment
    ADDRESS = 0x30
    BALANCE = 0x31
    CALLER = 0x33
    CALLVALUE = 0x34
    CALLDATALOAD = 0x35
    CALLDATASIZE = 0x36
    GASPRICE = 0x3a
    TIMESTAMP = 0x42
    NUMBER = 0x43
    DIFFICULTY = 0x44
    GASLIMIT = 0x45
    
    # Stack, Memory, Storage
    POP = 0x50
    MLOAD = 0x51
    MSTORE = 0x52
    SLOAD = 0x54
    SSTORE = 0x55
    JUMP = 0x56
    JUMPI = 0x57
    PC = 0x58
    MSIZE = 0x59
    GAS = 0x5a
    JUMPDEST = 0x5b
    
    # Push operations
    PUSH1 = 0x60
    PUSH32 = 0x7f
    
    # Duplication operations
    DUP1 = 0x80
    DUP16 = 0x8f
    
    # Exchange operations
    SWAP1 = 0x90
    SWAP16 = 0x9f
    
    # Logging
    LOG0 = 0xa0
    LOG4 = 0xa4
    
    # System operations
    CREATE = 0xf0
    CALL = 0xf1
    RETURN = 0xf3
    REVERT = 0xfd
    
    # Halt
    STOP = 0x00

@dataclass
class EVMContext:
    """EVM execution context"""
    caller: str
    origin: str
    gas_price: int
    gas_limit: int
    value: int
    data: bytes
    block_number: int
    timestamp: int
    difficulty: int

@dataclass
class EVMState:
    """EVM execution state"""
    stack: List[int]
    memory: bytearray
    storage: Dict[int, int]
    pc: int  # Program counter
    gas_used: int
    logs: List[Dict]
    return_data: bytes
    stopped: bool
    reverted: bool

class EVM:
    """Ethereum Virtual Machine implementation"""
    
    def __init__(self):
        self.accounts: Dict[str, Dict] = {}
        self.gas_costs = {
            EVMOpcode.ADD: 3,
            EVMOpcode.MUL: 5,
            EVMOpcode.SUB: 3,
            EVMOpcode.DIV: 5,
            EVMOpcode.MOD: 5,
            EVMOpcode.LT: 3,
            EVMOpcode.GT: 3,
            EVMOpcode.EQ: 3,
            EVMOpcode.AND: 3,
            EVMOpcode.OR: 3,
            EVMOpcode.XOR: 3,
            EVMOpcode.NOT: 3,
            EVMOpcode.SHA3: 30,
            EVMOpcode.POP: 2,
            EVMOpcode.MLOAD: 3,
            EVMOpcode.MSTORE: 3,
            EVMOpcode.SLOAD: 200,
            EVMOpcode.SSTORE: 5000,
            EVMOpcode.JUMP: 8,
            EVMOpcode.JUMPI: 10,
            EVMOpcode.STOP: 0,
        }
    
    def create_account(self, address: str, balance: int = 0, code: bytes = b''):
        """Create a new account"""
        self.accounts[address] = {
            'balance': balance,
            'code': code,
            'storage': {},
            'nonce': 0
        }
    
    def get_account(self, address: str) -> Dict:
        """Get account or create empty one"""
        if address not in self.accounts:
            self.create_account(address)
        return self.accounts[address]
    
    def execute(self, address: str, context: EVMContext, code: bytes = None) -> Tuple[EVMState, bool]:
        """Execute contract code"""
        account = self.get_account(address)
        
        if code is None:
            code = account['code'] if account['code'] else b''
        
        state = EVMState(
            stack=[],
            memory=bytearray(),
            storage=account['storage'].copy(),
            pc=0,
            gas_used=0,
            logs=[],
            return_data=b'',
            stopped=False,
            reverted=False
        )
        
        while state.pc < len(code) and not state.stopped and not state.reverted:
            if state.gas_used >= context.gas_limit:
                state.reverted = True
                break
                
            opcode = code[state.pc]
            
            try:
                self._execute_opcode(opcode, code, state, context, address)
            except Exception as e:
                print(f"EVM execution error: {e}")
                state.reverted = True
                break
            
            if opcode not in [EVMOpcode.JUMP, EVMOpcode.JUMPI]:
                state.pc += 1
        
        # Update account storage if not reverted
        if not state.reverted:
            account['storage'].update(state.storage)
        
        return state, not state.reverted
    
    def _execute_opcode(self, opcode: int, code: bytes, state: EVMState, context: EVMContext, address: str):
        """Execute a single opcode"""
        # Consume gas
        gas_cost = self.gas_costs.get(EVMOpcode(opcode) if opcode in [op.value for op in EVMOpcode] else None, 1)
        state.gas_used += gas_cost
        
        if opcode == EVMOpcode.STOP:
            state.stopped = True
            
        elif opcode == EVMOpcode.ADD:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append((a + b) % (2**256))
            
        elif opcode == EVMOpcode.MUL:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append((a * b) % (2**256))
            
        elif opcode == EVMOpcode.SUB:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append((a - b) % (2**256))
            
        elif opcode == EVMOpcode.DIV:
            b = state.stack.pop()
            a = state.stack.pop()
            if b == 0:
                state.stack.append(0)
            else:
                state.stack.append(a // b)
                
        elif opcode == EVMOpcode.MOD:
            b = state.stack.pop()
            a = state.stack.pop()
            if b == 0:
                state.stack.append(0)
            else:
                state.stack.append(a % b)
                
        elif opcode == EVMOpcode.LT:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(1 if a < b else 0)
            
        elif opcode == EVMOpcode.GT:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(1 if a > b else 0)
            
        elif opcode == EVMOpcode.EQ:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(1 if a == b else 0)
            
        elif opcode == EVMOpcode.AND:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(a & b)
            
        elif opcode == EVMOpcode.OR:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(a | b)
            
        elif opcode == EVMOpcode.XOR:
            b = state.stack.pop()
            a = state.stack.pop()
            state.stack.append(a ^ b)
            
        elif opcode == EVMOpcode.NOT:
            a = state.stack.pop()
            state.stack.append((2**256 - 1) ^ a)
            
        elif opcode == EVMOpcode.SHA3:
            offset = state.stack.pop()
            length = state.stack.pop()
            data = state.memory[offset:offset+length]
            hash_result = hashlib.sha3_256(data).digest()
            state.stack.append(int.from_bytes(hash_result, byteorder='big'))
            
        elif opcode == EVMOpcode.ADDRESS:
            state.stack.append(int(address, 16) if isinstance(address, str) else address)
            
        elif opcode == EVMOpcode.BALANCE:
            addr = state.stack.pop()
            addr_str = f"0x{addr:040x}"
            account = self.get_account(addr_str)
            state.stack.append(account['balance'])
            
        elif opcode == EVMOpcode.CALLER:
            state.stack.append(int(context.caller, 16) if isinstance(context.caller, str) else context.caller)
            
        elif opcode == EVMOpcode.CALLVALUE:
            state.stack.append(context.value)
            
        elif opcode == EVMOpcode.CALLDATASIZE:
            state.stack.append(len(context.data))
            
        elif opcode == EVMOpcode.TIMESTAMP:
            state.stack.append(context.timestamp)
            
        elif opcode == EVMOpcode.NUMBER:
            state.stack.append(context.block_number)
            
        elif opcode == EVMOpcode.DIFFICULTY:
            state.stack.append(context.difficulty)
            
        elif opcode == EVMOpcode.GASLIMIT:
            state.stack.append(context.gas_limit)
            
        elif opcode == EVMOpcode.POP:
            state.stack.pop()
            
        elif opcode == EVMOpcode.MLOAD:
            offset = state.stack.pop()
            self._extend_memory(state.memory, offset, 32)
            data = state.memory[offset:offset+32]
            state.stack.append(int.from_bytes(data.ljust(32, b'\x00'), byteorder='big'))
            
        elif opcode == EVMOpcode.MSTORE:
            offset = state.stack.pop()
            value = state.stack.pop()
            self._extend_memory(state.memory, offset, 32)
            value_bytes = value.to_bytes(32, byteorder='big')
            state.memory[offset:offset+32] = value_bytes
            
        elif opcode == EVMOpcode.SLOAD:
            key = state.stack.pop()
            value = state.storage.get(key, 0)
            state.stack.append(value)
            
        elif opcode == EVMOpcode.SSTORE:
            key = state.stack.pop()
            value = state.stack.pop()
            state.storage[key] = value
            
        elif opcode == EVMOpcode.JUMP:
            dest = state.stack.pop()
            state.pc = dest
            
        elif opcode == EVMOpcode.JUMPI:
            dest = state.stack.pop()
            condition = state.stack.pop()
            if condition != 0:
                state.pc = dest
                
        elif opcode == EVMOpcode.PC:
            state.stack.append(state.pc)
            
        elif opcode == EVMOpcode.MSIZE:
            state.stack.append(len(state.memory))
            
        elif opcode == EVMOpcode.GAS:
            state.stack.append(context.gas_limit - state.gas_used)
            
        elif EVMOpcode.PUSH1 <= opcode <= EVMOpcode.PUSH32:
            push_size = opcode - EVMOpcode.PUSH1 + 1
            if state.pc + push_size < len(code):
                value_bytes = code[state.pc + 1:state.pc + 1 + push_size]
                value = int.from_bytes(value_bytes, byteorder='big')
                state.stack.append(value)
                state.pc += push_size  # Skip the immediate bytes
                
        elif EVMOpcode.DUP1 <= opcode <= EVMOpcode.DUP16:
            dup_index = opcode - EVMOpcode.DUP1 + 1
            if len(state.stack) >= dup_index:
                value = state.stack[-dup_index]
                state.stack.append(value)
                
        elif EVMOpcode.SWAP1 <= opcode <= EVMOpcode.SWAP16:
            swap_index = opcode - EVMOpcode.SWAP1 + 1
            if len(state.stack) > swap_index:
                state.stack[-1], state.stack[-swap_index-1] = state.stack[-swap_index-1], state.stack[-1]
                
        elif opcode == EVMOpcode.RETURN:
            offset = state.stack.pop()
            length = state.stack.pop()
            state.return_data = bytes(state.memory[offset:offset+length])
            state.stopped = True
            
        elif opcode == EVMOpcode.REVERT:
            offset = state.stack.pop()
            length = state.stack.pop()
            state.return_data = bytes(state.memory[offset:offset+length])
            state.reverted = True
            
        # Skip unknown opcodes for now
    
    def _extend_memory(self, memory: bytearray, offset: int, size: int):
        """Extend memory if needed"""
        required_size = offset + size
        if len(memory) < required_size:
            memory.extend(b'\x00' * (required_size - len(memory)))
    
    def deploy_contract(self, deployer: str, code: bytes, value: int = 0) -> str:
        """Deploy a smart contract"""
        # Simple address generation (in real EVM this is more complex)
        deployer_account = self.get_account(deployer)
        nonce = deployer_account['nonce']
        deployer_account['nonce'] += 1
        
        contract_address = hashlib.sha256(f"{deployer}{nonce}".encode()).hexdigest()[:40]
        contract_address = f"0x{contract_address}"
        
        self.create_account(contract_address, value, code)
        return contract_address
    
    def call_contract(self, caller: str, contract_address: str, data: bytes, value: int, gas_limit: int, context: EVMContext) -> Tuple[bytes, bool, int]:
        """Call a smart contract"""
        call_context = EVMContext(
            caller=caller,
            origin=context.origin,
            gas_price=context.gas_price,
            gas_limit=gas_limit,
            value=value,
            data=data,
            block_number=context.block_number,
            timestamp=context.timestamp,
            difficulty=context.difficulty
        )
        
        state, success = self.execute(contract_address, call_context)
        return state.return_data, success, state.gas_used