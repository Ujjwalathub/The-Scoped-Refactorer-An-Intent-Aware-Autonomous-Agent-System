"""
Agent - Layer 1: Reasoning (OpenClaw-style Agent)
Analyzes code and generates structured intent models
"""
import re
from pathlib import Path
from typing import Dict, Any, List
from logger import RefactorerLogger, LogLevel


class RefactoringAgent:
    """
    The reasoning layer that analyzes code and suggests improvements.
    Outputs structured Intent Models rather than direct commands.
    """
    
    def __init__(self, logger: RefactorerLogger):
        """Initialize the agent with a logger"""
        self.logger = logger
        self.logger.log(LogLevel.INFO, "Refactoring Agent initialized")
    
    def analyze_and_generate_intent(self, 
                                   file_path: str, 
                                   user_request: str = "Clean this up") -> Dict[str, Any]:
        """
        Analyze a file and generate an intent model for refactoring.
        
        Args:
            file_path: Path to the file to analyze
            user_request: User's refactoring request
            
        Returns:
            Intent model dictionary
        """
        self.logger.log(LogLevel.INFO, f"Analyzing file: {file_path}")
        
        # Read and analyze the file
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            self.logger.log_error(e, f"Failed to read {file_path}")
            raise
        
        # Perform analysis
        analysis = self._analyze_code(content, file_path)
        
        # Generate proposed changes
        refactored_content = self._generate_refactored_code(content, analysis, file_path)
        
        # Create intent model
        intent = self._create_intent_model(
            file_path=file_path,
            original_content=content,
            refactored_content=refactored_content,
            analysis=analysis,
            user_request=user_request
        )
        
        return intent
    
    def _analyze_code(self, content: str, file_path: str) -> Dict[str, Any]:
        """
        Analyze code quality and identify improvement opportunities.
        """
        analysis = {
            "issues": [],
            "suggestions": [],
            "metrics": {}
        }
        
        # Check for missing docstrings
        if self._is_python_file(file_path):
            if not content.strip().startswith('"""') and not content.strip().startswith("'''"):
                analysis["issues"].append("Missing module docstring")
                analysis["suggestions"].append("Add comprehensive module documentation")
            
            # Check for function/class definitions without docstrings
            func_pattern = r'^\s*def\s+(\w+)\s*\([^)]*\):'
            class_pattern = r'^\s*class\s+(\w+)'
            
            for match in re.finditer(func_pattern, content, re.MULTILINE):
                func_name = match.group(1)
                # Check if next line has docstring
                lines_after = content[match.end():match.end()+200]
                if not lines_after.strip().startswith(('"""', "'''")):
                    analysis["issues"].append(f"Function '{func_name}' missing docstring")
            
            for match in re.finditer(class_pattern, content, re.MULTILINE):
                class_name = match.group(1)
                lines_after = content[match.end():match.end()+200]
                if not lines_after.strip().startswith(('"""', "'''")):
                    analysis["issues"].append(f"Class '{class_name}' missing docstring")
        
        # Check for inconsistent spacing
        if '\t' in content and '    ' in content:
            analysis["issues"].append("Mixed tabs and spaces")
            analysis["suggestions"].append("Standardize indentation to 4 spaces")
        
        # Count lines and calculate metrics
        lines = content.split('\n')
        analysis["metrics"]["total_lines"] = len(lines)
        analysis["metrics"]["non_empty_lines"] = len([l for l in lines if l.strip()])
        
        return analysis
    
    def _generate_refactored_code(self, content: str, analysis: Dict[str, Any], file_path: str) -> str:
        """
        Generate refactored version of the code based on analysis.
        """
        refactored = content
        
        # Add module docstring if missing
        if "Missing module docstring" in analysis["issues"]:
            module_name = Path(file_path).stem
            docstring = f'"""\n{module_name.replace("_", " ").title()} Module\n\nThis module provides functionality for {module_name}.\n"""\n\n'
            refactored = docstring + refactored
        
        # Add function docstrings
        if self._is_python_file(file_path):
            refactored = self._add_function_docstrings(refactored)
        
        # Fix mixed indentation
        if "Mixed tabs and spaces" in analysis["issues"]:
            refactored = refactored.replace('\t', '    ')
        
        return refactored
    
    def _add_function_docstrings(self, content: str) -> str:
        """Add docstrings to functions that are missing them"""
        lines = content.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            result.append(line)
            
            # Check if this is a function definition
            if re.match(r'^\s*def\s+(\w+)\s*\([^)]*\):', line):
                indent = len(line) - len(line.lstrip())
                # Check if next line has docstring
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if not next_line.startswith(('"""', "'''")):
                        # Add a simple docstring
                        func_name = re.match(r'^\s*def\s+(\w+)', line).group(1)
                        docstring_indent = ' ' * (indent + 4)
                        result.append(f'{docstring_indent}"""')
                        result.append(f'{docstring_indent}{func_name.replace("_", " ").title()}.')
                        result.append(f'{docstring_indent}"""')
            
            i += 1
        
        return '\n'.join(result)
    
    def _create_intent_model(self, 
                            file_path: str,
                            original_content: str,
                            refactored_content: str,
                            analysis: Dict[str, Any],
                            user_request: str) -> Dict[str, Any]:
        """
        Create a structured intent model.
        """
        # Calculate risk score based on changes
        risk_score = self._calculate_risk_score(original_content, refactored_content)
        
        intent = {
            "intent": "refactor_code",
            "target_file": file_path,
            "reasoning": f"Addressing code quality issues: {', '.join(analysis['issues'][:3]) if analysis['issues'] else 'Code cleanup and documentation'}",
            "user_request": user_request,
            "proposed_change": refactored_content,
            "risk_score": risk_score,
            "analysis": analysis,
            "original_content": original_content,
            "changes_summary": {
                "issues_found": len(analysis["issues"]),
                "suggestions": analysis["suggestions"],
                "lines_added": refactored_content.count('\n') - original_content.count('\n')
            }
        }
        
        return intent
    
    def _calculate_risk_score(self, original: str, refactored: str) -> int:
        """
        Calculate risk score (0-3) based on the extent of changes.
        0 = minimal changes (documentation only)
        1 = light refactoring
        2 = moderate refactoring
        3 = heavy refactoring
        """
        original_lines = original.split('\n')
        refactored_lines = refactored.split('\n')
        
        # Calculate difference ratio
        lines_changed = abs(len(refactored_lines) - len(original_lines))
        total_lines = max(len(original_lines), len(refactored_lines))
        
        if total_lines == 0:
            return 0
        
        change_ratio = lines_changed / total_lines
        
        if change_ratio < 0.1:
            return 0  # Minimal changes
        elif change_ratio < 0.3:
            return 1  # Light refactoring
        elif change_ratio < 0.5:
            return 2  # Moderate refactoring
        else:
            return 3  # Heavy refactoring
    
    def _is_python_file(self, file_path: str) -> bool:
        """Check if file is a Python file"""
        return Path(file_path).suffix == '.py'
