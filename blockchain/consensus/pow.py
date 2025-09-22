import hashlib
import time
from typing import List
from blockchain.core.blocks import Block, BlockHeader
from blockchain.core.transactions import Transaction
from blockchain.core.merkle import MerkleTree

class ProofOfWork:
    """Proof of Work consensus mechanism similar to Ethash"""
    
    def __init__(self, difficulty: int = 4):
        self.difficulty = difficulty
        self.target = "0" * difficulty
    
    def calculate_target_hash(self, block_data: str, nonce: int) -> str:
        """Calculate hash with nonce (simplified Ethash-like algorithm)"""
        # Combine block data with nonce
        combined = f"{block_data}:{nonce}"
        
        # Apply multiple rounds of hashing (simplified version of Ethash)
        hash_result = combined
        for _ in range(3):  # Simplified iteration count
            hash_result = hashlib.sha256(hash_result.encode()).hexdigest()
        
        return hash_result
    
    def mine_block(self, block: Block) -> Block:
        """Mine a block using Proof of Work"""
        print(f"Mining block with difficulty {self.difficulty}...")
        start_time = time.time()
        
        # Create block data string for hashing
        block_data = f"{block.header.previous_hash}{block.header.merkle_root}{block.header.timestamp}"
        
        nonce = 0
        while True:
            # Calculate hash with current nonce
            hash_result = self.calculate_target_hash(block_data, nonce)
            
            # Check if hash meets difficulty target
            if hash_result.startswith(self.target):
                # Update block with successful nonce and hash
                block.header.nonce = nonce
                block.hash = hash_result
                
                mining_time = time.time() - start_time
                print(f"Block mined! Nonce: {nonce}, Hash: {hash_result}")
                print(f"Mining time: {mining_time:.2f} seconds")
                return block
            
            nonce += 1
            
            # Progress indicator
            if nonce % 10000 == 0:
                print(f"Trying nonce: {nonce}")
    
    def validate_block(self, block: Block) -> bool:
        """Validate a mined block"""
        # Recreate block data for validation
        block_data = f"{block.header.previous_hash}{block.header.merkle_root}{block.header.timestamp}"
        
        # Calculate hash with the block's nonce
        calculated_hash = self.calculate_target_hash(block_data, block.header.nonce)
        
        # Check if hash matches and meets difficulty
        return (calculated_hash == block.hash and 
                calculated_hash.startswith(self.target))
    
    def adjust_difficulty(self, blocks: List[Block], target_time: int = 30) -> int:
        """Adjust mining difficulty based on block times"""
        if len(blocks) < 2:
            return self.difficulty
        
        # Calculate average block time
        time_diff = blocks[-1].header.timestamp - blocks[-2].header.timestamp
        
        if time_diff < target_time / 2:
            return self.difficulty + 1  # Increase difficulty
        elif time_diff > target_time * 2:
            return max(1, self.difficulty - 1)  # Decrease difficulty
        
        return self.difficulty