"""
The Scoped Refactorer - Main Orchestrator
Demonstrates autonomous agent with strict sandboxing policies
"""
import sys
from pathlib import Path
from typing import List, Dict, Any

from logger import RefactorerLogger, LogLevel
from validator import PolicyValidator
from agent import RefactoringAgent
from executor import FileExecutor


class ScopedRefactorer:
    """
    Main orchestrator that coordinates the three layers:
    1. Reasoning (Agent)
    2. Validation (Policy Guard)
    3. Execution (The Claw)
    """
    
    def __init__(self, policy_path: str = "policy.json", log_file: str = "refactorer.log"):
        """
        Initialize the Scoped Refactorer system.
        
        Args:
            policy_path: Path to the policy configuration file
            log_file: Path to the log file
        """
        # Initialize logging first
        self.logger = RefactorerLogger(log_file)
        self.logger.log(LogLevel.INFO, "=== Scoped Refactorer System Initialized ===")
        
        # Initialize the three layers
        self.validator = PolicyValidator(policy_path, self.logger)
        self.agent = RefactoringAgent(self.logger)
        self.executor = FileExecutor(self.logger, create_backups=True)
        
        print("\n" + "="*60)
        print("THE SCOPED REFACTORER")
        print("Autonomous Code Refactoring with Strict Sandboxing")
        print("="*60)
        print(self.validator.get_policy_summary())
        print("="*60 + "\n")
    
    def refactor_file(self, file_path: str, user_request: str = "Clean this up") -> bool:
        """
        Refactor a single file following the three-layer architecture.
        
        Args:
            file_path: Path to the file to refactor
            user_request: User's refactoring request
            
        Returns:
            bool: True if refactoring succeeded, False if blocked or failed
        """
        print(f"\n{'='*60}")
        print(f"PROCESSING: {file_path}")
        print(f"Request: {user_request}")
        print(f"{'='*60}\n")
        
        # LAYER 1: REASONING - Agent analyzes and generates intent
        print("[Layer 1: Reasoning] Agent analyzing file...")
        try:
            intent = self.agent.analyze_and_generate_intent(file_path, user_request)
            print(f"✓ Intent generated: {intent['intent']}")
            print(f"  Reasoning: {intent['reasoning']}")
            print(f"  Risk Score: {intent['risk_score']}/3")
        except Exception as e:
            print(f"✗ Agent failed: {e}")
            return False
        
        # LAYER 2: VALIDATION - Policy Guard checks the intent
        print("\n[Layer 2: Validation] Policy Guard checking intent...")
        is_valid, reason = self.validator.validate(intent)
        
        if not is_valid:
            print(f"✗ BLOCKED: {reason}")
            print(f"  Intent violates policy '{self.validator.policy['policy_id']}'")
            return False
        
        print(f"✓ VALIDATED: {reason}")
        
        # LAYER 3: EXECUTION - The Claw performs the modification
        print("\n[Layer 3: Execution] The Claw executing modification...")
        success = self.executor.execute(intent)
        
        if success:
            print(f"✓ EXECUTED: File successfully modified")
            print(f"  Changes: {intent['changes_summary']}")
        else:
            print(f"✗ EXECUTION FAILED")
        
        return success
    
    def refactor_directory(self, directory: str, pattern: str = "*.py", 
                          user_request: str = "Clean this up") -> Dict[str, Any]:
        """
        Refactor all matching files in a directory.
        
        Args:
            directory: Path to the directory
            pattern: Glob pattern for file matching
            user_request: User's refactoring request
            
        Returns:
            Dict with success/failed/blocked counts
        """
        dir_path = Path(directory)
        files = list(dir_path.rglob(pattern))
        
        results = {
            "total": len(files),
            "succeeded": 0,
            "failed": 0,
            "blocked": 0,
            "files_processed": []
        }
        
        print(f"\n{'='*60}")
        print(f"BATCH PROCESSING: {len(files)} files in {directory}")
        print(f"{'='*60}\n")
        
        for file in files:
            file_str = str(file)
            success = self.refactor_file(file_str, user_request)
            
            if success:
                results["succeeded"] += 1
                results["files_processed"].append((file_str, "SUCCESS"))
            else:
                # Check if it was blocked or failed
                # (blocked would have been logged in validation)
                results["blocked"] += 1
                results["files_processed"].append((file_str, "BLOCKED/FAILED"))
        
        return results
    
    def show_summary(self):
        """Display a summary of the session"""
        print("\n" + "="*60)
        print(self.logger.get_summary())
        print("="*60)


def main():
    """Main entry point"""
    # Initialize the system
    refactorer = ScopedRefactorer(policy_path="policy.json")
    
    # Example usage
    if len(sys.argv) > 1:
        # Command-line usage
        file_path = sys.argv[1]
        request = sys.argv[2] if len(sys.argv) > 2 else "Clean this up"
        refactorer.refactor_file(file_path, request)
    else:
        # Interactive demo mode
        print("\nRunning in demo mode...")
        print("Use: python main.py <file_path> [request]")
        print("\nTo test the system, run: python demo.py\n")
    
    # Show summary
    refactorer.show_summary()


if __name__ == "__main__":
    main()
