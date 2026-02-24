"""
Executor - Layer 3: Execution (The Claw)
Performs actual file modifications after validation
"""
import shutil
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from logger import RefactorerLogger, LogLevel


class FileExecutor:
    """
    The execution layer that performs actual file writing.
    Physically isolated from the Reasoning layer and only triggers upon validation.
    """
    
    def __init__(self, logger: RefactorerLogger, create_backups: bool = True):
        """
        Initialize the executor.
        
        Args:
            logger: Logger instance for tracking executions
            create_backups: Whether to create backups before modifications
        """
        self.logger = logger
        self.create_backups = create_backups
        self.backup_dir = Path("./backups")
        
        if self.create_backups:
            self.backup_dir.mkdir(exist_ok=True)
        
        self.logger.log(LogLevel.INFO, "File Executor initialized")
    
    def execute(self, intent: Dict[str, Any]) -> bool:
        """
        Execute the validated intent.
        
        Args:
            intent: Validated intent model
            
        Returns:
            bool: True if execution succeeded, False otherwise
        """
        target_file = Path(intent['target_file'])
        
        try:
            # Create backup if enabled
            if self.create_backups and target_file.exists():
                self._create_backup(target_file)
            
            # Ensure parent directory exists
            target_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Execute the intent
            if intent['intent'] == 'refactor_code':
                success = self._execute_refactor(intent)
            elif intent['intent'] == 'add_documentation':
                success = self._execute_documentation(intent)
            else:
                self.logger.log_execution(intent, False, f"Unknown intent type: {intent['intent']}")
                return False
            
            if success:
                self.logger.log_execution(
                    intent, 
                    True, 
                    f"Successfully modified {target_file}"
                )
            
            return success
            
        except Exception as e:
            self.logger.log_error(e, f"Execution failed for {target_file}")
            self.logger.log_execution(intent, False, str(e))
            return False
    
    def _create_backup(self, file_path: Path):
        """Create a timestamped backup of the file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = self.backup_dir / backup_name
        
        shutil.copy2(file_path, backup_path)
        self.logger.log(
            LogLevel.INFO, 
            f"Backup created: {backup_path}",
            {"original": str(file_path), "backup": str(backup_path)}
        )
    
    def _execute_refactor(self, intent: Dict[str, Any]) -> bool:
        """Execute a code refactoring intent"""
        target_file = Path(intent['target_file'])
        new_content = intent['proposed_change']
        
        try:
            with open(target_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            self.logger.log(
                LogLevel.SUCCESS,
                f"Refactored: {target_file}",
                {
                    "issues_addressed": intent.get('analysis', {}).get('issues', []),
                    "lines_added": intent.get('changes_summary', {}).get('lines_added', 0)
                }
            )
            return True
            
        except Exception as e:
            self.logger.log_error(e, f"Failed to write {target_file}")
            return False
    
    def _execute_documentation(self, intent: Dict[str, Any]) -> bool:
        """Execute a documentation addition intent"""
        target_file = Path(intent['target_file'])
        new_content = intent['proposed_change']
        
        try:
            with open(target_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            self.logger.log(
                LogLevel.SUCCESS,
                f"Added documentation to: {target_file}"
            )
            return True
            
        except Exception as e:
            self.logger.log_error(e, f"Failed to write {target_file}")
            return False
    
    def rollback(self, file_path: Path) -> bool:
        """
        Attempt to rollback a file to its most recent backup.
        
        Args:
            file_path: Path to the file to rollback
            
        Returns:
            bool: True if rollback succeeded
        """
        # Find most recent backup
        backups = sorted(
            self.backup_dir.glob(f"{file_path.stem}_*{file_path.suffix}"),
            reverse=True
        )
        
        if not backups:
            self.logger.log(LogLevel.WARNING, f"No backup found for {file_path}")
            return False
        
        try:
            latest_backup = backups[0]
            shutil.copy2(latest_backup, file_path)
            self.logger.log(
                LogLevel.SUCCESS,
                f"Rolled back {file_path} from {latest_backup}"
            )
            return True
            
        except Exception as e:
            self.logger.log_error(e, f"Rollback failed for {file_path}")
            return False
