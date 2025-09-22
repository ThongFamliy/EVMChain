#!/usr/bin/env python3
"""
Modular Blockchain Implementation
A simplified blockchain with PoW consensus, EVM-like architecture, and modular design
"""

import sys
import time
from blockchain.blockchain import Blockchain
from blockchain.core.transactions import Transaction

class BlockchainCLI:
    """Command-line interface for the blockchain"""
    
    def __init__(self):
        self.blockchain = Blockchain(difficulty=3)  # Lower difficulty for demo
        print("🔗 Modular Blockchain System Initialized")
        print(f"Genesis block hash: {self.blockchain.get_latest_block().hash}")
        print("-" * 60)
    
    def show_menu(self):
        """Display the main menu"""
        print("\n🚀 Modular Blockchain Operations:")
        print("1. Create Transaction")
        print("2. Mine Block")
        print("3. Show Chain Info")
        print("4. Show Balance")
        print("5. Validate Chain")
        print("6. Show Pending Transactions")
        print("7. Auto Demo")
        print("0. Exit")
        print("-" * 40)
    
    def create_transaction(self):
        """Create a new transaction"""
        try:
            from_addr = input("From address: ")
            to_addr = input("To address: ")
            amount = float(input("Amount: "))
            data = input("Data (optional): ") or None
            
            tx = Transaction(
                from_address=from_addr,
                to_address=to_addr,
                amount=amount,
                timestamp=time.time(),
                data=data
            )
            
            if self.blockchain.add_transaction(tx):
                print(f"✅ Transaction added: {tx.tx_hash}")
            else:
                print("❌ Invalid transaction")
        except ValueError:
            print("❌ Invalid input format")
    
    def mine_block(self):
        """Mine a new block"""
        miner_addr = input("Miner address: ")
        
        if len(self.blockchain.transaction_pool.pending_transactions) == 0:
            print("⚠️ No pending transactions to mine")
            return
        
        print("⛏️ Starting mining process...")
        block = self.blockchain.mine_pending_transactions(miner_addr)
        
        if block:
            print(f"✅ Block mined successfully!")
            print(f"   Block hash: {block.hash}")
            print(f"   Transactions: {len(block.transactions)}")
        else:
            print("❌ Mining failed")
    
    def show_chain_info(self):
        """Display blockchain information"""
        info = self.blockchain.get_chain_info()
        print(f"\n📊 Blockchain Information:")
        print(f"   Length: {info['length']} blocks")
        print(f"   Difficulty: {info['difficulty']}")
        print(f"   Pending Transactions: {info['pending_transactions']}")
        print(f"   Latest Block Hash: {info['latest_block_hash'][:20]}...")
        print(f"   Chain Valid: {'✅' if info['is_valid'] else '❌'}")
    
    def show_balance(self):
        """Show balance for an address"""
        address = input("Address: ")
        balance = self.blockchain.get_balance(address)
        print(f"💰 Balance for {address}: {balance}")
    
    def validate_chain(self):
        """Validate the entire blockchain"""
        is_valid = self.blockchain.is_chain_valid()
        print(f"🔍 Chain validation: {'✅ Valid' if is_valid else '❌ Invalid'}")
    
    def show_pending_transactions(self):
        """Show pending transactions"""
        pending = self.blockchain.transaction_pool.pending_transactions
        print(f"\n📋 Pending Transactions ({len(pending)}):")
        for tx in pending:
            print(f"   {tx.tx_hash[:16]}... | {tx.from_address[:8]} → {tx.to_address[:8]} | {tx.amount}")
    
    def auto_demo(self):
        """Run an automated demonstration"""
        print("🎯 Running Auto Demo...")
        
        # Create some sample transactions
        transactions = [
            ("Alice", "Bob", 10.5),
            ("Bob", "Charlie", 5.0),
            ("Charlie", "Alice", 2.5),
        ]
        
        for from_addr, to_addr, amount in transactions:
            tx = Transaction(
                from_address=from_addr,
                to_address=to_addr,
                amount=amount,
                timestamp=time.time()
            )
            self.blockchain.add_transaction(tx)
            print(f"➕ Added transaction: {from_addr} → {to_addr} ({amount})")
        
        # Mine a block
        print("\n⛏️ Mining block...")
        block = self.blockchain.mine_pending_transactions("Miner1")
        
        if block:
            print("✅ Demo completed successfully!")
            self.show_chain_info()
        else:
            print("❌ Demo mining failed")
    
    def run(self):
        """Main application loop"""
        while True:
            self.show_menu()
            
            try:
                choice = input("Select option: ").strip()
                
                if choice == "1":
                    self.create_transaction()
                elif choice == "2":
                    self.mine_block()
                elif choice == "3":
                    self.show_chain_info()
                elif choice == "4":
                    self.show_balance()
                elif choice == "5":
                    self.validate_chain()
                elif choice == "6":
                    self.show_pending_transactions()
                elif choice == "7":
                    self.auto_demo()
                elif choice == "0":
                    print("👋 Goodbye!")
                    break
                else:
                    print("❌ Invalid choice")
            
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main entry point"""
    print("=" * 60)
    print("🔗 MODULAR BLOCKCHAIN SYSTEM")
    print("   Multi-language implementation with PoW consensus")
    print("   Languages: Python, Rust, C/C++, Assembly")
    print("   Architecture: EVM + SVM compatible")
    print("=" * 60)
    
    cli = BlockchainCLI()
    cli.run()

if __name__ == "__main__":
    main()