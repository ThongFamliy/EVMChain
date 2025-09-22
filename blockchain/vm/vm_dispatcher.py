"""
Virtual Machine Dispatcher
Routes transactions to appropriate VM (EVM or SVM) based on transaction type
"""

import json
import time
from typing import Dict, Any, Optional, Tuple
from enum import Enum

from blockchain.vm.evm import EVM, EVMContext
from blockchain.vm.svm import SVMRuntime, SVMContext, SVMAccountInfo

class VMType(Enum):
    """Virtual Machine types"""
    EVM = "evm"
    SVM = "svm"
    SIMPLE = "simple"  # Our original simple VM

class VMDispatcher:
    """Dispatcher to route transactions to appropriate VM"""
    
    def __init__(self):
        self.evm = EVM()
        self.svm = SVMRuntime()
        self.vm_stats = {
            VMType.EVM: {"transactions": 0, "gas_used": 0},
            VMType.SVM: {"transactions": 0, "compute_units": 0},
            VMType.SIMPLE: {"transactions": 0, "instructions": 0}
        }
        
        # Initialize some demo accounts
        self._initialize_demo_accounts()
    
    def _initialize_demo_accounts(self):
        """Initialize demo accounts for both VMs"""
        # EVM demo accounts
        self.evm.create_account("0x1234567890123456789012345678901234567890", 1000000)
        self.evm.create_account("0xabcdefabcdefabcdefabcdefabcdefabcdefabcd", 500000)
        
        # SVM demo accounts
        self.svm.create_account("Alice11111111111111111111111111111111", 1000000000)  # 1 SOL in lamports
        self.svm.create_account("Bob11111111111111111111111111111111", 500000000)   # 0.5 SOL
    
    def determine_vm_type(self, transaction_data: Dict[str, Any]) -> VMType:
        """Determine which VM to use based on transaction data"""
        # Check for VM type in transaction data
        if 'vm_type' in transaction_data:
            vm_type_str = transaction_data['vm_type'].lower()
            if vm_type_str == 'evm':
                return VMType.EVM
            elif vm_type_str == 'svm':
                return VMType.SVM
            elif vm_type_str == 'simple':
                return VMType.SIMPLE
        
        # Auto-detect based on address format
        to_address = transaction_data.get('to_address', '')
        
        # EVM addresses are 40 hex characters (with or without 0x prefix)
        if to_address.startswith('0x') and len(to_address) == 42:
            return VMType.EVM
        elif len(to_address) == 40 and all(c in '0123456789abcdefABCDEF' for c in to_address):
            return VMType.EVM
        
        # SVM addresses are base58 strings, typically 32-44 characters
        elif len(to_address) >= 32 and not to_address.startswith('0x'):
            return VMType.SVM
        
        # Default to simple VM
        return VMType.SIMPLE
    
    def execute_transaction(self, transaction_data: Dict[str, Any], block_context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute transaction using appropriate VM"""
        vm_type = self.determine_vm_type(transaction_data)
        
        result = {
            'success': False,
            'vm_type': vm_type.value,
            'gas_used': 0,
            'compute_units': 0,
            'return_data': b'',
            'logs': [],
            'error': None
        }
        
        try:
            if vm_type == VMType.EVM:
                result.update(self._execute_evm_transaction(transaction_data, block_context))
            elif vm_type == VMType.SVM:
                result.update(self._execute_svm_transaction(transaction_data, block_context))
            elif vm_type == VMType.SIMPLE:
                result.update(self._execute_simple_transaction(transaction_data, block_context))
            
            # Update stats
            self.vm_stats[vm_type]["transactions"] += 1
            
        except Exception as e:
            result['error'] = str(e)
            result['success'] = False
        
        return result
    
    def _execute_evm_transaction(self, transaction_data: Dict[str, Any], block_context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute transaction on EVM"""
        caller = transaction_data.get('from_address', '0x0000000000000000000000000000000000000000')
        to_address = transaction_data.get('to_address', '')
        value = int(transaction_data.get('amount', 0))
        data = transaction_data.get('data', '')
        
        # Convert data string to bytes
        if isinstance(data, str):
            if data.startswith('0x'):
                try:
                    data_bytes = bytes.fromhex(data[2:])
                except ValueError:
                    data_bytes = data.encode('utf-8')
            else:
                data_bytes = data.encode('utf-8')
        else:
            data_bytes = b''
        
        # Create EVM context
        context = EVMContext(
            caller=caller,
            origin=caller,
            gas_price=20000000000,  # 20 gwei
            gas_limit=21000,
            value=value,
            data=data_bytes,
            block_number=block_context.get('block_number', 0),
            timestamp=int(block_context.get('timestamp', time.time())),
            difficulty=block_context.get('difficulty', 1000000)
        )
        
        # Check if it's a contract call or transfer
        to_account = self.evm.get_account(to_address)
        if to_account['code']:  # Contract call
            return_data, success, gas_used = self.evm.call_contract(
                caller, to_address, data_bytes, value, context.gas_limit, context
            )
            
            self.vm_stats[VMType.EVM]["gas_used"] += gas_used
            
            return {
                'success': success,
                'gas_used': gas_used,
                'return_data': return_data,
                'logs': []
            }
        else:  # Simple transfer
            # Transfer value between accounts
            from_account = self.evm.get_account(caller)
            
            if from_account['balance'] >= value:
                from_account['balance'] -= value
                to_account['balance'] += value
                
                return {
                    'success': True,
                    'gas_used': 21000,  # Standard transfer gas
                    'return_data': b'',
                    'logs': []
                }
            else:
                return {
                    'success': False,
                    'gas_used': 21000,
                    'return_data': b'',
                    'logs': [],
                    'error': 'Insufficient balance'
                }
    
    def _execute_svm_transaction(self, transaction_data: Dict[str, Any], block_context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute transaction on SVM"""
        program_id = transaction_data.get('to_address', '')
        instruction_data = transaction_data.get('data', '')
        
        # Convert instruction data
        if isinstance(instruction_data, str):
            instruction_data = instruction_data.encode('utf-8')
        
        # Create SVM context
        accounts = [
            SVMAccountInfo(
                key=transaction_data.get('from_address', ''),
                lamports=1000000,
                data=bytearray(),
                owner='System1111111111111111111111111111111111111',
                executable=False,
                rent_epoch=0
            )
        ]
        
        context = SVMContext(
            program_id=program_id,
            accounts=accounts,
            instruction_data=instruction_data,
            clock_sysvar={
                'slot': block_context.get('block_number', 0),
                'epoch_start_timestamp': int(block_context.get('timestamp', time.time())),
                'epoch': 0,
                'leader_schedule_epoch': 0,
                'unix_timestamp': int(time.time())
            }
        )
        
        # Check if program exists
        if program_id in self.svm.programs:
            success, message = self.svm.execute_program(program_id, context)
            
            compute_units = 200000  # Fixed compute units for demo
            self.vm_stats[VMType.SVM]["compute_units"] += compute_units
            
            return {
                'success': success,
                'compute_units': compute_units,
                'return_data': message.encode('utf-8'),
                'logs': [message]
            }
        else:
            # Handle as SOL transfer
            from_addr = transaction_data.get('from_address', '')
            to_addr = transaction_data.get('to_address', '')
            amount = int(transaction_data.get('amount', 0))
            
            if self.svm.transfer_sol(from_addr, to_addr, amount):
                return {
                    'success': True,
                    'compute_units': 150,  # Transfer compute units
                    'return_data': b'Transfer successful',
                    'logs': [f'Transferred {amount} lamports from {from_addr} to {to_addr}']
                }
            else:
                return {
                    'success': False,
                    'compute_units': 150,
                    'return_data': b'Transfer failed',
                    'logs': ['Transfer failed: insufficient funds or invalid accounts'],
                    'error': 'Transfer failed'
                }
    
    def _execute_simple_transaction(self, transaction_data: Dict[str, Any], block_context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute transaction on simple VM (original implementation)"""
        # Simple transaction execution for compatibility
        return {
            'success': True,
            'instructions': 1,
            'return_data': b'Simple transaction executed',
            'logs': ['Simple VM transaction processed']
        }
    
    def deploy_contract(self, vm_type: VMType, deployer: str, code: bytes, **kwargs) -> str:
        """Deploy contract to specified VM"""
        if vm_type == VMType.EVM:
            return self.evm.deploy_contract(deployer, code, kwargs.get('value', 0))
        elif vm_type == VMType.SVM:
            program_id = kwargs.get('program_id', f"Program{int(time.time())}")
            self.svm.deploy_program(program_id, code)
            return program_id
        else:
            raise ValueError(f"Contract deployment not supported for {vm_type}")
    
    def get_account_balance(self, vm_type: VMType, address: str) -> int:
        """Get account balance from specified VM"""
        if vm_type == VMType.EVM:
            account = self.evm.get_account(address)
            return account['balance']
        elif vm_type == VMType.SVM:
            account = self.svm.get_account_info(address)
            return account.lamports if account else 0
        else:
            return 0
    
    def get_vm_stats(self) -> Dict[str, Any]:
        """Get VM execution statistics"""
        return {
            'vm_stats': self.vm_stats,
            'evm_accounts': len(self.evm.accounts),
            'svm_accounts': len(self.svm.accounts),
            'svm_programs': len(self.svm.programs)
        }