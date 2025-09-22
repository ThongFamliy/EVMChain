// Simple Virtual Machine for Smart Contract Execution
// This is a basic VM interpreter similar to EVM concepts

use std::collections::HashMap;
use std::fmt;

#[derive(Debug, Clone)]
pub enum Instruction {
    Push(i64),      // Push value to stack
    Pop,            // Pop value from stack
    Add,            // Add top two stack values
    Sub,            // Subtract top two stack values
    Mul,            // Multiply top two stack values
    Store(String),  // Store top stack value in variable
    Load(String),   // Load variable value to stack
    Jump(usize),    // Jump to instruction
    JumpIf(usize),  // Jump if top stack value is non-zero
    Call(String),   // Call external function
    Return,         // Return from execution
    Halt,           // Stop execution
}

#[derive(Debug)]
pub struct VMState {
    stack: Vec<i64>,
    variables: HashMap<String, i64>,
    program_counter: usize,
    call_stack: Vec<usize>,
    gas_used: u64,
    gas_limit: u64,
}

impl VMState {
    pub fn new(gas_limit: u64) -> Self {
        VMState {
            stack: Vec::new(),
            variables: HashMap::new(),
            program_counter: 0,
            call_stack: Vec::new(),
            gas_used: 0,
            gas_limit,
        }
    }

    pub fn push(&mut self, value: i64) -> Result<(), String> {
        if self.stack.len() >= 1024 {
            return Err("Stack overflow".to_string());
        }
        self.stack.push(value);
        Ok(())
    }

    pub fn pop(&mut self) -> Result<i64, String> {
        self.stack.pop().ok_or("Stack underflow".to_string())
    }

    pub fn consume_gas(&mut self, amount: u64) -> Result<(), String> {
        if self.gas_used + amount > self.gas_limit {
            return Err("Out of gas".to_string());
        }
        self.gas_used += amount;
        Ok(())
    }
}

pub struct SimpleVM {
    pub state: VMState,
}

impl SimpleVM {
    pub fn new(gas_limit: u64) -> Self {
        SimpleVM {
            state: VMState::new(gas_limit),
        }
    }

    pub fn execute(&mut self, instructions: &[Instruction]) -> Result<Vec<i64>, String> {
        while self.state.program_counter < instructions.len() {
            let instruction = &instructions[self.state.program_counter];
            
            match self.execute_instruction(instruction) {
                Ok(should_continue) => {
                    if !should_continue {
                        break;
                    }
                }
                Err(e) => return Err(e),
            }
            
            self.state.program_counter += 1;
        }
        
        Ok(self.state.stack.clone())
    }

    fn execute_instruction(&mut self, instruction: &Instruction) -> Result<bool, String> {
        self.state.consume_gas(1)?;
        
        match instruction {
            Instruction::Push(value) => {
                self.state.push(*value)?;
            }
            
            Instruction::Pop => {
                self.state.pop()?;
            }
            
            Instruction::Add => {
                let b = self.state.pop()?;
                let a = self.state.pop()?;
                self.state.push(a + b)?;
            }
            
            Instruction::Sub => {
                let b = self.state.pop()?;
                let a = self.state.pop()?;
                self.state.push(a - b)?;
            }
            
            Instruction::Mul => {
                let b = self.state.pop()?;
                let a = self.state.pop()?;
                self.state.push(a * b)?;
            }
            
            Instruction::Store(var_name) => {
                let value = self.state.pop()?;
                self.state.variables.insert(var_name.clone(), value);
            }
            
            Instruction::Load(var_name) => {
                let value = self.state.variables.get(var_name)
                    .copied()
                    .unwrap_or(0);
                self.state.push(value)?;
            }
            
            Instruction::Jump(addr) => {
                if *addr >= 1000 {
                    return Err("Invalid jump address".to_string());
                }
                self.state.program_counter = *addr;
                return Ok(true);
            }
            
            Instruction::JumpIf(addr) => {
                let condition = self.state.pop()?;
                if condition != 0 {
                    if *addr >= 1000 {
                        return Err("Invalid jump address".to_string());
                    }
                    self.state.program_counter = *addr;
                    return Ok(true);
                }
            }
            
            Instruction::Call(func_name) => {
                self.state.call_stack.push(self.state.program_counter);
                // Simplified external function calls
                match func_name.as_str() {
                    "balance" => {
                        self.state.push(1000)?; // Mock balance
                    }
                    "timestamp" => {
                        use std::time::{SystemTime, UNIX_EPOCH};
                        let timestamp = SystemTime::now()
                            .duration_since(UNIX_EPOCH)
                            .unwrap()
                            .as_secs() as i64;
                        self.state.push(timestamp)?;
                    }
                    _ => {
                        return Err(format!("Unknown function: {}", func_name));
                    }
                }
            }
            
            Instruction::Return => {
                if let Some(return_addr) = self.state.call_stack.pop() {
                    self.state.program_counter = return_addr;
                } else {
                    return Ok(false); // End execution
                }
            }
            
            Instruction::Halt => {
                return Ok(false); // End execution
            }
        }
        
        Ok(true)
    }

    pub fn get_gas_used(&self) -> u64 {
        self.state.gas_used
    }

    pub fn get_stack(&self) -> &Vec<i64> {
        &self.state.stack
    }
}

// Smart contract interface
pub struct SmartContract {
    pub bytecode: Vec<Instruction>,
    pub address: String,
}

impl SmartContract {
    pub fn new(address: String, bytecode: Vec<Instruction>) -> Self {
        SmartContract { address, bytecode }
    }

    pub fn execute(&self, gas_limit: u64) -> Result<Vec<i64>, String> {
        let mut vm = SimpleVM::new(gas_limit);
        vm.execute(&self.bytecode)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_basic_arithmetic() {
        let mut vm = SimpleVM::new(1000);
        let instructions = vec![
            Instruction::Push(10),
            Instruction::Push(5),
            Instruction::Add,
        ];
        
        let result = vm.execute(&instructions).unwrap();
        assert_eq!(result, vec![15]);
    }

    #[test]
    fn test_variables() {
        let mut vm = SimpleVM::new(1000);
        let instructions = vec![
            Instruction::Push(42),
            Instruction::Store("x".to_string()),
            Instruction::Load("x".to_string()),
        ];
        
        let result = vm.execute(&instructions).unwrap();
        assert_eq!(result, vec![42]);
    }
}