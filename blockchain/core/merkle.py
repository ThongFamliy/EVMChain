import hashlib
from typing import List, Optional

class MerkleTree:
    """Merkle tree implementation for transaction verification"""
    
    def __init__(self, data: List[str]):
        self.data = data
        self.tree = self.build_tree()
        self.root = self.tree[0] if self.tree else None
    
    def hash_data(self, data: str) -> str:
        """Hash data using SHA-256"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def hash_pair(self, left: str, right: str) -> str:
        """Hash a pair of nodes"""
        return self.hash_data(left + right)
    
    def build_tree(self) -> List[str]:
        """Build the merkle tree from transaction data"""
        if not self.data:
            return []
        
        # Hash all data items
        tree = [self.hash_data(item) for item in self.data]
        
        # Build tree level by level
        while len(tree) > 1:
            next_level = []
            
            for i in range(0, len(tree), 2):
                left = tree[i]
                right = tree[i + 1] if i + 1 < len(tree) else tree[i]  # Duplicate last node if odd
                next_level.append(self.hash_pair(left, right))
            
            tree = next_level
        
        return tree
    
    def get_root(self) -> Optional[str]:
        """Get the merkle root"""
        return self.root
    
    def generate_proof(self, index: int) -> List[dict]:
        """Generate merkle proof for a specific transaction"""
        if index >= len(self.data):
            return []
        
        proof = []
        tree_levels = [self.data]
        current_level = [self.hash_data(item) for item in self.data]
        
        while len(current_level) > 1:
            tree_levels.append(current_level[:])
            next_level = []
            
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else current_level[i]
                next_level.append(self.hash_pair(left, right))
            
            current_level = next_level
        
        # Generate proof path
        current_index = index
        for level in tree_levels[1:]:  # Skip the data level
            sibling_index = current_index ^ 1  # XOR to get sibling
            if sibling_index < len(level):
                proof.append({
                    'hash': level[sibling_index],
                    'direction': 'right' if current_index % 2 == 0 else 'left'
                })
            current_index //= 2
        
        return proof
    
    @staticmethod
    def verify_proof(data: str, proof: List[dict], root: str) -> bool:
        """Verify a merkle proof"""
        current_hash = hashlib.sha256(data.encode()).hexdigest()
        
        for proof_item in proof:
            if proof_item['direction'] == 'right':
                current_hash = hashlib.sha256((current_hash + proof_item['hash']).encode()).hexdigest()
            else:
                current_hash = hashlib.sha256((proof_item['hash'] + current_hash).encode()).hexdigest()
        
        return current_hash == root