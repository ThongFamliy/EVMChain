import hashlib
import json
import time
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class BlockHeader:
    """Block header containing metadata"""
    version: int
    previous_hash: str
    merkle_root: str
    timestamp: float
    difficulty: int
    nonce: int = 0
    
    def to_dict(self):
        return {
            'version': self.version,
            'previous_hash': self.previous_hash,
            'merkle_root': self.merkle_root,
            'timestamp': self.timestamp,
            'difficulty': self.difficulty,
            'nonce': self.nonce
        }

class Block:
    """Core blockchain block implementation"""
    
    def __init__(self, header: BlockHeader, transactions: List[dict], block_hash: Optional[str] = None):
        self.header = header
        self.transactions = transactions
        self.hash = block_hash or self.calculate_hash()
        
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of the block"""
        block_data = {
            'header': self.header.to_dict(),
            'transactions': self.transactions
        }
        block_string = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def to_dict(self):
        return {
            'header': self.header.to_dict(),
            'transactions': self.transactions,
            'hash': self.hash
        }
    
    @classmethod
    def genesis_block(cls):
        """Create the genesis block"""
        header = BlockHeader(
            version=1,
            previous_hash="0" * 64,
            merkle_root="0" * 64,
            timestamp=time.time(),
            difficulty=4,
            nonce=0
        )
        return cls(header, [])
    
    def is_valid_hash(self) -> bool:
        """Check if block hash meets difficulty requirements"""
        target = "0" * self.header.difficulty
        return self.hash.startswith(target)