import time
from typing import List, Optional, Dict, Any
from blockchain.core.blocks import Block, BlockHeader
from blockchain.core.transactions import Transaction, TransactionPool
from blockchain.core.merkle import MerkleTree
from blockchain.consensus.pow import ProofOfWork
from blockchain.vm.vm_dispatcher import VMDispatcher, VMType

class Blockchain:
    """Main blockchain implementation with modular architecture"""
    
    def __init__(self, difficulty: int = 4):
        self.chain: List[Block] = []
        self.transaction_pool = TransactionPool()
        self.consensus = ProofOfWork(difficulty)
        self.mining_reward = 50.0
        self.vm_dispatcher = VMDispatcher()
        
        # Create genesis block
        self.create_genesis_block()
    
    def create_genesis_block(self):
        """Create and add the genesis block"""
        genesis = Block.genesis_block()
        genesis = self.consensus.mine_block(genesis)
        self.chain.append(genesis)
        print("Genesis block created and mined!")
    
    def get_latest_block(self) -> Block:
        """Get the latest block in the chain"""
        return self.chain[-1]
    
    def add_transaction(self, transaction: Transaction) -> bool:
        """Add transaction to the pool"""
        if transaction.is_valid():
            return self.transaction_pool.add_transaction(transaction)
        return False
    
    def create_block(self, miner_address: str) -> Block:
        """Create a new block with pending transactions"""
        # Get pending transactions
        pending_txs = self.transaction_pool.get_transactions(100)
        
        # Add mining reward transaction
        reward_tx = Transaction(
            from_address="",  # System reward
            to_address=miner_address,
            amount=self.mining_reward,
            timestamp=time.time(),
            data="Mining reward"
        )
        
        # Combine all transactions
        all_transactions = [tx.to_dict() for tx in pending_txs] + [reward_tx.to_dict()]
        
        # Calculate merkle root
        tx_hashes = [tx['tx_hash'] for tx in all_transactions]
        merkle_tree = MerkleTree(tx_hashes)
        merkle_root = merkle_tree.get_root() or "0" * 64
        
        # Create block header
        header = BlockHeader(
            version=1,
            previous_hash=self.get_latest_block().hash,
            merkle_root=merkle_root,
            timestamp=time.time(),
            difficulty=self.consensus.difficulty
        )
        
        # Create and mine block
        new_block = Block(header, all_transactions)
        return new_block
    
    def mine_pending_transactions(self, miner_address: str) -> Optional[Block]:
        """Mine a new block with pending transactions"""
        print(f"\nMining new block for miner: {miner_address}")
        
        # Create new block
        new_block = self.create_block(miner_address)
        
        # Mine the block
        mined_block = self.consensus.mine_block(new_block)
        
        # Add to chain if valid
        if self.is_valid_block(mined_block):
            # Execute smart contract transactions
            self._execute_block_transactions(mined_block)
            
            self.chain.append(mined_block)
            
            # Remove mined transactions from pool
            tx_hashes = [tx['tx_hash'] for tx in mined_block.transactions]
            self.transaction_pool.remove_transactions(tx_hashes)
            
            # Adjust difficulty
            self.consensus.difficulty = self.consensus.adjust_difficulty(self.chain)
            
            print(f"Block #{len(self.chain)} added to chain!")
            return mined_block
        else:
            print("Invalid block - mining failed!")
            return None
    
    def is_valid_block(self, block: Block) -> bool:
        """Validate a block"""
        # Check PoW validation
        if not self.consensus.validate_block(block):
            return False
        
        # Check previous hash
        if block.header.previous_hash != self.get_latest_block().hash:
            return False
        
        # Validate transactions
        for tx_data in block.transactions:
            if tx_data['from_address'] != "":  # Skip reward transactions
                tx = Transaction(**{k: v for k, v in tx_data.items() if k != 'signature'})
                if not tx.is_valid():
                    return False
        
        return True
    
    def is_chain_valid(self) -> bool:
        """Validate the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Validate current block
            if not self.is_valid_block(current_block):
                return False
            
            # Check chain continuity
            if current_block.header.previous_hash != previous_block.hash:
                return False
        
        return True
    
    def get_balance(self, address: str) -> float:
        """Calculate balance for an address"""
        balance = 0.0
        
        for block in self.chain:
            for tx in block.transactions:
                if tx['from_address'] == address:
                    balance -= tx['amount']
                if tx['to_address'] == address:
                    balance += tx['amount']
        
        return balance
    
    def get_chain_info(self) -> dict:
        """Get blockchain information"""
        return {
            'length': len(self.chain),
            'difficulty': self.consensus.difficulty,
            'pending_transactions': len(self.transaction_pool.pending_transactions),
            'latest_block_hash': self.get_latest_block().hash,
            'is_valid': self.is_chain_valid()
        }
    
    def _execute_block_transactions(self, block: Block):
        """Execute smart contract transactions in a block"""
        block_context = {
            'block_number': len(self.chain),
            'timestamp': block.header.timestamp,
            'difficulty': block.header.difficulty,
            'miner': 'unknown'
        }
        
        for tx_data in block.transactions:
            if tx_data.get('data'):  # Transaction has contract data
                try:
                    result = self.vm_dispatcher.execute_transaction(tx_data, block_context)
                    if result['success']:
                        print(f"✅ Contract execution successful ({result['vm_type']})")
                    else:
                        print(f"❌ Contract execution failed: {result.get('error', 'Unknown error')}")
                except Exception as e:
                    print(f"❌ Transaction execution error: {e}")
    
    def deploy_contract(self, deployer: str, vm_type: VMType, code: bytes, **kwargs) -> str:
        """Deploy a smart contract"""
        return self.vm_dispatcher.deploy_contract(vm_type, deployer, code, **kwargs)
    
    def get_vm_balance(self, vm_type: VMType, address: str) -> int:
        """Get balance from specific VM"""
        return self.vm_dispatcher.get_account_balance(vm_type, address)
    
    def get_vm_stats(self) -> Dict[str, Any]:
        """Get VM execution statistics"""
        return self.vm_dispatcher.get_vm_stats()