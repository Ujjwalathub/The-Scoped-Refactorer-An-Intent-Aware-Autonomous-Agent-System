"""
Logging System for The Scoped Refactorer
Provides traceability and audit trail for all decisions
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from enum import Enum


class LogLevel(Enum):
    """Log level enumeration"""
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    BLOCKED = "BLOCKED"
    ERROR = "ERROR"


class RefactorerLogger:
    """
    Centralized logging system for tracking all agent decisions,
    validations, and executions.
    """
    
    def __init__(self, log_file: str = "refactorer.log"):
        """Initialize logger with specified log file"""
        self.log_file = Path(log_file)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._initialize_log()
    
    def _initialize_log(self):
        """Create/initialize the log file"""
        if not self.log_file.exists():
            self.log_file.write_text(f"=== Scoped Refactorer Log - Session {self.session_id} ===\n")
    
    def _format_entry(self, level: LogLevel, message: str, details: Dict[str, Any] = None) -> str:
        """Format a log entry with timestamp and details"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [{level.value}] {message}"
        
        if details:
            entry += f"\n  Details: {json.dumps(details, indent=2)}"
        
        return entry + "\n"
    
    def log(self, level: LogLevel, message: str, details: Dict[str, Any] = None):
        """Write a log entry"""
        entry = self._format_entry(level, message, details)
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(entry)
        
        # Also print to console for real-time feedback
        print(entry.strip())
    
    def log_intent(self, intent: Dict[str, Any]):
        """Log an agent intent"""
        self.log(
            LogLevel.INFO,
            f"Agent Intent Generated: {intent.get('intent', 'unknown')}",
            intent
        )
    
    def log_validation(self, intent: Dict[str, Any], result: bool, reason: str):
        """Log a validation decision"""
        level = LogLevel.SUCCESS if result else LogLevel.BLOCKED
        message = f"[VALIDATED]: {reason}" if result else f"[BLOCKED]: {reason}"
        
        self.log(level, message, {
            "target_file": intent.get("target_file"),
            "intent_type": intent.get("intent"),
            "allowed": result
        })
    
    def log_execution(self, intent: Dict[str, Any], success: bool, message: str):
        """Log an execution result"""
        level = LogLevel.SUCCESS if success else LogLevel.ERROR
        self.log(level, f"Execution: {message}", {
            "target_file": intent.get("target_file"),
            "intent": intent.get("intent"),
            "success": success
        })
    
    def log_error(self, error: Exception, context: str = ""):
        """Log an error"""
        self.log(
            LogLevel.ERROR,
            f"Error occurred: {str(error)}",
            {"context": context, "error_type": type(error).__name__}
        )
    
    def get_summary(self) -> str:
        """Generate a summary of the session"""
        if not self.log_file.exists():
            return "No logs available"
        
        content = self.log_file.read_text(encoding='utf-8')
        
        # Count different log types
        info_count = content.count("[INFO]")
        success_count = content.count("[SUCCESS]")
        blocked_count = content.count("[BLOCKED]")
        error_count = content.count("[ERROR]")
        
        summary = f"""
Session Summary (ID: {self.session_id})
==========================================
Total Operations: {info_count}
Successful: {success_count}
Blocked: {blocked_count}
Errors: {error_count}
==========================================
        """
        
        return summary.strip()
