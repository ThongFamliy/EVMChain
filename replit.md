# Overview

This project is a comprehensive modular blockchain implementation featuring both Ethereum Virtual Machine (EVM) and Solana Virtual Machine (SVM) support. The system demonstrates core blockchain concepts including Proof of Work consensus, smart contract execution, transaction processing, and multi-VM architecture. It features a fully functional blockchain with block mining, transaction pools, Merkle tree verification, smart contract deployment and execution capabilities, and an interactive command-line interface. The project serves as both an educational tool and a demonstration of modern blockchain architectures with cross-platform virtual machine compatibility.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Architecture Pattern
The project follows a modular layered architecture separating concerns into distinct modules:

**Blockchain Layer**: The main `Blockchain` class orchestrates all operations, managing the chain state, transaction pool, and consensus mechanism. This provides a clean API for higher-level operations while delegating specific responsibilities to specialized modules.

**Core Components**: 
- **Blocks**: Implements block structure with headers containing metadata (version, previous hash, merkle root, timestamp, difficulty, nonce) and transaction lists
- **Transactions**: Handles transaction creation, validation, and hashing with support for smart contract data payloads
- **Merkle Trees**: Provides cryptographic verification of transaction integrity within blocks

**Virtual Machines**:
- **EVM (Ethereum Virtual Machine)**: Full implementation with opcodes, gas system, stack machine, and smart contract execution capabilities
- **SVM (Solana Virtual Machine)**: eBPF-like runtime with register-based execution model and Solana program architecture
- **VM Dispatcher**: Intelligent routing system that automatically determines which VM to use based on transaction characteristics

**Consensus Mechanism**: Uses a simplified Proof of Work algorithm inspired by Ethash, requiring miners to find a nonce that produces a hash starting with a configurable number of zeros.

**Smart Contract Support**: Full deployment and execution capabilities for both EVM (Ethereum-style) and SVM (Solana-style) smart contracts with gas/compute unit metering.

**Transaction Processing**: Enhanced transaction pool system that handles both traditional transfers and smart contract transactions, with automatic VM routing and execution during block processing.

## Design Decisions

**Modular Structure**: Each component is isolated in its own module to enable easy testing, modification, and extension without affecting other parts of the system. The VM layer is completely modular with separate implementations for EVM and SVM.

**Multi-Language Architecture**: Core blockchain logic in Python, virtual machines in Python/Rust, with support for C/C++ components and extensibility for additional languages.

**Cross-Platform VM Support**: Automatic detection and routing between EVM (Ethereum-compatible) and SVM (Solana-compatible) virtual machines based on transaction addressing and format.

**Simplified PoW**: Uses a reduced-complexity version of Proof of Work with configurable difficulty to make mining feasible for demonstration purposes while maintaining the core security concepts.

**In-Memory Storage**: All blockchain data and VM state stored in memory for simplicity, making it suitable for educational use and testing without requiring external database dependencies.

**Enhanced CLI Interface**: Comprehensive interactive interface supporting traditional transactions, smart contract deployment (EVM/SVM), contract execution, VM statistics, and blockchain inspection capabilities.

# External Dependencies

The project is designed to be largely self-contained with minimal external dependencies:

**Core Dependencies**: 
- Python standard library modules (hashlib, json, time, typing, dataclasses, sys, enum)
- Rust toolchain for VM components (optional for enhanced performance)
- Basic C/C++ toolchain support

**Virtual Machine Libraries**: Self-implemented EVM and SVM runtimes with no external dependencies, providing full control over execution environments.

**No Database**: No external database systems required - all data and VM state maintained in memory during runtime.

**No Network Layer**: Currently operates as a single-node blockchain without peer-to-peer networking, focusing on core blockchain mechanics and smart contract execution rather than distributed systems complexity.

**Development Tools**: Supports both workflow-based execution and direct CLI interaction for development and testing.