#!/usr/bin/env python3
"""
Modular Blockchain Implementation
A simplified blockchain with PoW consensus, EVM-like architecture, and modular design
"""

import sys
import time
from blockchain.blockchain import Blockchain
from blockchain.core.transactions import Transaction
from blockchain.vm.vm_dispatcher import VMType
from blockchain.vm.evm import EVM
from blockchain.vm.svm import SVMProgramBuilder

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
        print("7. Deploy Smart Contract")
        print("8. Show VM Stats")
        print("9. Auto Demo")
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
    
    def deploy_contract(self):
        """Deploy a smart contract"""
        print("\n🚀 Smart Contract Deployment")
        print("1. Deploy EVM Contract (Ethereum-like)")
        print("2. Deploy SVM Contract (Solana-like)")
        
        vm_choice = input("Choose VM (1-2): ").strip()
        
        if vm_choice == "1":
            self._deploy_evm_contract()
        elif vm_choice == "2":
            self._deploy_svm_contract()
        else:
            print("❌ Invalid choice")
    
    def _deploy_evm_contract(self):
        """Deploy an EVM contract"""
        deployer = input("Deployer address: ")
        
        print("\nChoose contract type:")
        print("1. Simple storage contract")
        print("2. Counter contract")
        
        contract_choice = input("Choice (1-2): ").strip()
        
        if contract_choice == "1":
            # Simple storage contract bytecode (simplified)
            code = bytes([0x60, 0x80, 0x60, 0x40, 0x52])  # Basic setup
        elif contract_choice == "2":
            # Counter contract bytecode (simplified)
            code = bytes([0x60, 0x00, 0x80, 0x80, 0x55])  # Store 0 at position 0
        else:
            print("❌ Invalid choice")
            return
        
        try:
            contract_address = self.blockchain.deploy_contract(deployer, VMType.EVM, code)
            print(f"✅ EVM Contract deployed at: {contract_address}")
            
            # Create a transaction to deploy the contract
            tx = Transaction(
                from_address=deployer,
                to_address=contract_address,
                amount=0,
                timestamp=time.time(),
                data=f"evm_deploy:{contract_address}"
            )
            
            if self.blockchain.add_transaction(tx):
                print(f"✅ Deployment transaction added: {tx.tx_hash}")
            
        except Exception as e:
            print(f"❌ Contract deployment failed: {e}")
    
    def _deploy_svm_contract(self):
        """Deploy an SVM contract"""
        deployer = input("Deployer address: ")
        program_id = input("Program ID (or press Enter for auto): ").strip()
        
        if not program_id:
            program_id = f"Program{int(time.time())}"
        
        print("\nChoose program type:")
        print("1. Hello World program")
        print("2. Counter program")
        
        program_choice = input("Choice (1-2): ").strip()
        
        # Build SVM program bytecode
        builder = SVMProgramBuilder()
        
        if program_choice == "1":
            # Hello World: just move values and exit
            builder.mov_immediate(1, 42).exit_program()
        elif program_choice == "2":
            # Counter: increment a value
            builder.mov_immediate(1, 0).add_immediate(1, 1).exit_program()
        else:
            print("❌ Invalid choice")
            return
        
        try:
            code = builder.build()
            contract_address = self.blockchain.deploy_contract(deployer, VMType.SVM, code, program_id=program_id)
            print(f"✅ SVM Program deployed: {contract_address}")
            
            # Create a transaction to deploy the program
            tx = Transaction(
                from_address=deployer,
                to_address=contract_address,
                amount=0,
                timestamp=time.time(),
                data=f"svm_deploy:{contract_address}"
            )
            
            if self.blockchain.add_transaction(tx):
                print(f"✅ Deployment transaction added: {tx.tx_hash}")
            
        except Exception as e:
            print(f"❌ Program deployment failed: {e}")
    
    def show_vm_stats(self):
        """Show VM execution statistics"""
        stats = self.blockchain.get_vm_stats()
        
        print("\n📊 Virtual Machine Statistics:")
        print(f"   EVM Accounts: {stats['evm_accounts']}")
        print(f"   SVM Accounts: {stats['svm_accounts']}")
        print(f"   SVM Programs: {stats['svm_programs']}")
        
        print("\n📈 Execution Stats:")
        for vm_type, vm_stats in stats['vm_stats'].items():
            print(f"   {vm_type.value.upper()}:")
            for metric, value in vm_stats.items():
                print(f"     {metric}: {value}")
    
    def auto_demo(self):
        """Run an automated demonstration"""
        print("🎯 Running Auto Demo...")
        
        # Create some sample transactions (traditional)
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
        
        # Add some smart contract transactions
        print("\n📝 Creating smart contract transactions...")
        
        # EVM transaction
        evm_tx = Transaction(
            from_address="0x1234567890123456789012345678901234567890",
            to_address="0xabcdefabcdefabcdefabcdefabcdefabcdefabcd",
            amount=0,
            timestamp=time.time(),
            data="evm_call:store(42)"
        )
        self.blockchain.add_transaction(evm_tx)
        print("➕ Added EVM contract call")
        
        # SVM transaction  
        svm_tx = Transaction(
            from_address="Alice11111111111111111111111111111111",
            to_address="Bob11111111111111111111111111111111",
            amount=1000000,  # 0.001 SOL in lamports
            timestamp=time.time(),
            data="svm_transfer"
        )
        self.blockchain.add_transaction(svm_tx)
        print("➕ Added SVM transaction")
        
        # Mine a block
        print("\n⛏️ Mining block...")
        block = self.blockchain.mine_pending_transactions("Miner1")
        
        if block:
            print("✅ Demo completed successfully!")
            self.show_chain_info()
            self.show_vm_stats()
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
                    self.deploy_contract()
                elif choice == "8":
                    self.show_vm_stats()
                elif choice == "9":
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