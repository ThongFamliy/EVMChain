import hashlib
import json
import time
from dataclasses import dataclass
from typing import Optional

@dataclass
class Transaction:
    """Core transaction structure"""
    from_address: str
    to_address: str
    amount: float
    timestamp: float
    data: Optional[str] = None
    signature: Optional[str] = None
    tx_hash: Optional[str] = None
    
    def __post_init__(self):
        if self.tx_hash is None:
            self.tx_hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of the transaction"""
        tx_data = {
            'from_address': self.from_address,
            'to_address': self.to_address,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'data': self.data
        }
        tx_string = json.dumps(tx_data, sort_keys=True)
        return hashlib.sha256(tx_string.encode()).hexdigest()
    
    def to_dict(self):
        return {
            'from_address': self.from_address,
            'to_address': self.to_address,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'data': self.data,
            'signature': self.signature,
            'tx_hash': self.tx_hash
        }
    
    def is_valid(self) -> bool:
        """Basic transaction validation"""
        if self.amount <= 0:
            return False
        if self.from_address == self.to_address:
            return False
        if self.tx_hash != self.calculate_hash():
            return False
        return True

class TransactionPool:
    """Transaction pool (mempool) for pending transactions"""
    
    def __init__(self):
        self.pending_transactions = []
        self.max_pool_size = 1000
    
    def add_transaction(self, transaction: Transaction) -> bool:
        """Add transaction to pool if valid"""
        if not transaction.is_valid():
            return False
        
        if len(self.pending_transactions) >= self.max_pool_size:
            return False
        
        # Check for duplicate transactions
        for tx in self.pending_transactions:
            if tx.tx_hash == transaction.tx_hash:
                return False
        
        self.pending_transactions.append(transaction)
        return True
    
    def get_transactions(self, count: int = 100):
        """Get transactions for next block"""
        return self.pending_transactions[:count]
    
    def remove_transactions(self, tx_hashes: list):
        """Remove transactions from pool after being mined"""
        self.pending_transactions = [
            tx for tx in self.pending_transactions 
            if tx.tx_hash not in tx_hashes
        ]