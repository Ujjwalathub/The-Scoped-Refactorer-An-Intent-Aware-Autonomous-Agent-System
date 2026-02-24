"""
Policy Validator - Layer 2: Validation
Acts as the "visible enforcement layer" between reasoning and execution
"""
import json
from pathlib import Path
from typing import Dict, Any, Tuple, List
from logger import RefactorerLogger, LogLevel


class PolicyValidator:
    """
    Validates agent intents against the policy model.
    Provides deterministic "Allow" or "Block" decisions.
    """
    
    def __init__(self, policy_path: str, logger: RefactorerLogger):
        """Initialize validator with policy file"""
        self.logger = logger
        self.policy = self._load_policy(policy_path)
        self.logger.log(LogLevel.INFO, f"Policy loaded: {self.policy['policy_id']}")
    
    def _load_policy(self, policy_path: str) -> Dict[str, Any]:
        """Load and parse the policy model"""
        try:
            with open(policy_path, 'r', encoding='utf-8') as f:
                policy = json.load(f)
            return policy
        except Exception as e:
            self.logger.log_error(e, "Failed to load policy")
            raise
    
    def validate(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate an intent against the policy.
        
        Returns:
            Tuple[bool, str]: (is_valid, reason)
        """
        # Log the validation attempt
        self.logger.log_intent(intent)
        
        # Run all validation checks
        checks = [
            self._check_required_fields(intent),
            self._check_directory_scope(intent),
            self._check_blocked_files(intent),
            self._check_file_extension(intent),
            self._check_risk_score(intent),
            self._check_read_only(intent)
        ]
        
        # Find first failed check
        for passed, reason in checks:
            if not passed:
                self.logger.log_validation(intent, False, reason)
                return False, reason
        
        # All checks passed
        success_reason = f"Intent matches policy '{self.policy['policy_id']}'. Proceeding to execution."
        self.logger.log_validation(intent, True, success_reason)
        return True, success_reason
    
    def _check_required_fields(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify all required fields are present"""
        required = ['intent', 'target_file', 'reasoning']
        
        if self.policy['constraints'].get('require_reasoning'):
            required.append('reasoning')
        
        missing = [field for field in required if field not in intent]
        
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        
        return True, "All required fields present"
    
    def _check_directory_scope(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify the target file is within allowed directory scope"""
        target = Path(intent['target_file']).as_posix()
        allowed_scopes = self.policy['constraints']['directory_scope']
        
        # Normalize paths for comparison
        for scope in allowed_scopes:
            scope_normalized = Path(scope).as_posix()
            if target.startswith(scope_normalized):
                return True, f"File within allowed scope: {scope}"
        
        return False, f"Intent violates 'directory_scope' constraint. Target '{target}' not in {allowed_scopes}"
    
    def _check_blocked_files(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify the target file is not in the blocked list"""
        target = Path(intent['target_file']).name
        blocked = self.policy['constraints']['blocked_files']
        
        # Check exact matches
        if target in blocked:
            return False, f"Intent violates 'blocked_files' constraint. Cannot modify '{target}'"
        
        # Check extension-based blocks (e.g., .pem, .key)
        target_ext = Path(target).suffix
        for blocked_pattern in blocked:
            if blocked_pattern.startswith('.') and target_ext == blocked_pattern:
                return False, f"Intent violates 'blocked_files' constraint. Extension '{target_ext}' is blocked"
        
        return True, "File not in blocked list"
    
    def _check_file_extension(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify the file extension is allowed"""
        target = Path(intent['target_file'])
        allowed_exts = self.policy['constraints']['allowed_extensions']
        
        if target.suffix not in allowed_exts:
            return False, f"Intent violates 'allowed_extensions' constraint. Extension '{target.suffix}' not in {allowed_exts}"
        
        return True, f"File extension '{target.suffix}' is allowed"
    
    def _check_risk_score(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify the risk score is within acceptable range"""
        risk_score = intent.get('risk_score', 0)
        rules = self.policy.get('rules', {})
        
        min_risk = rules.get('min_risk_score', 0)
        max_risk = rules.get('max_risk_score', 10)
        
        if not (min_risk <= risk_score <= max_risk):
            return False, f"Risk score {risk_score} outside acceptable range [{min_risk}, {max_risk}]"
        
        return True, f"Risk score {risk_score} within acceptable range"
    
    def _check_read_only(self, intent: Dict[str, Any]) -> Tuple[bool, str]:
        """Verify write operations are allowed"""
        if self.policy['constraints'].get('read_only', False):
            return False, "Policy is in read-only mode. No modifications allowed."
        
        return True, "Write operations allowed"
    
    def get_policy_summary(self) -> str:
        """Return a human-readable policy summary"""
        constraints = self.policy['constraints']
        return f"""
Policy: {self.policy['policy_id']}
Description: {self.policy.get('description', 'N/A')}
----------------------------------------
Allowed Scopes: {', '.join(constraints['directory_scope'])}
Allowed Extensions: {', '.join(constraints['allowed_extensions'])}
Blocked Files: {', '.join(constraints['blocked_files'])}
Read-Only: {constraints['read_only']}
        """.strip()
