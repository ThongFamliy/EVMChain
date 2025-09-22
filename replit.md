# Overview

This project is a modular blockchain implementation written in Python that demonstrates core blockchain concepts including Proof of Work consensus, EVM-like architecture, and transaction processing. The system features a simplified but functional blockchain with block mining, transaction pools, Merkle tree verification, and a command-line interface for interaction. It's designed as an educational tool to understand blockchain fundamentals with clean, modular code architecture.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Architecture Pattern
The project follows a modular layered architecture separating concerns into distinct modules:

**Blockchain Layer**: The main `Blockchain` class orchestrates all operations, managing the chain state, transaction pool, and consensus mechanism. This provides a clean API for higher-level operations while delegating specific responsibilities to specialized modules.

**Core Components**: 
- **Blocks**: Implements block structure with headers containing metadata (version, previous hash, merkle root, timestamp, difficulty, nonce) and transaction lists
- **Transactions**: Handles transaction creation, validation, and hashing with support for optional data payloads
- **Merkle Trees**: Provides cryptographic verification of transaction integrity within blocks

**Consensus Mechanism**: Uses a simplified Proof of Work algorithm inspired by Ethash, requiring miners to find a nonce that produces a hash starting with a configurable number of zeros.

**Transaction Processing**: Implements a transaction pool system that collects pending transactions before they're included in blocks, with automatic mining rewards for successful block miners.

## Design Decisions

**Modular Structure**: Each component is isolated in its own module to enable easy testing, modification, and extension without affecting other parts of the system.

**Simplified PoW**: Uses a reduced-complexity version of Proof of Work with configurable difficulty to make mining feasible for demonstration purposes while maintaining the core security concepts.

**In-Memory Storage**: All blockchain data is stored in memory for simplicity, making it suitable for educational use and testing without requiring external database dependencies.

**CLI Interface**: Provides an interactive command-line interface for users to create transactions, mine blocks, and inspect blockchain state, making the system accessible for learning and experimentation.

# External Dependencies

The project is designed to be largely self-contained with minimal external dependencies:

**Standard Library Only**: Uses only Python standard library modules (hashlib, json, time, typing, dataclasses, sys) to minimize complexity and installation requirements.

**No Database**: No external database systems required - all data is maintained in memory during runtime.

**No Network Layer**: Currently operates as a single-node blockchain without peer-to-peer networking, focusing on core blockchain mechanics rather than distributed systems complexity.