import ast
import os
import subprocess
import json
from typing import Dict, Any
from analyzer.models import Report, SecurityFinding
from analyzer.analyzers.base import BaseAnalyzer

class ASTAnalyzer(BaseAnalyzer):
    """Analyzes AST for general AI agent patterns."""
    
    def analyze(self, target_path: str, report: Report) -> None:
        if not os.path.isdir(target_path) and not target_path.endswith('.py'):
            return # Only analyze Python for now
            
        files_to_check = []
        if os.path.isfile(target_path):
            files_to_check.append(target_path)
        else:
            for root, _, files in os.walk(target_path):
                for f in files:
                    if f.endswith('.py'):
                        files_to_check.append(os.path.join(root, f))
                        
        for file_path in files_to_check:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    tree = ast.parse(f.read(), filename=file_path)
                    
                # Basic check: Look for classes that might be tools or agents
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        if 'agent' in node.name.lower() or 'tool' in node.name.lower():
                            # This is just a structural metadata finding, optional to report
                            pass
            except Exception as e:
                pass


class BanditSecurityAnalyzer(BaseAnalyzer):
    """Integrates Bandit for static security analysis."""
    
    def analyze(self, target_path: str, report: Report) -> None:
        """Run Bandit against the target and parse the output."""
        try:
            # We run bandit as a subprocess and ask for JSON output
            result = subprocess.run(
                ["bandit", "-r", target_path, "-f", "json"],
                capture_output=True,
                text=True
            )
            
            # Bandit exits 0 if no issues, 1 if issues found
            if not result.stdout:
                return

            try:
                data = json.loads(result.stdout)
                for issue in data.get("results", []):
                    report.security_findings.append(SecurityFinding(
                        rule_id=issue.get("test_id", "UNKNOWN"),
                        severity=issue.get("issue_severity", "LOW"),
                        description=issue.get("issue_text", ""),
                        file=issue.get("filename"),
                        line=issue.get("line_number")
                    ))
            except json.JSONDecodeError:
                pass # Output wasn't JSON
                
        except FileNotFoundError:
            # Bandit not installed or not in PATH
            report.security_findings.append(SecurityFinding(
                rule_id="ENV_ERROR",
                severity="CRITICAL",
                description="Bandit executable not found. Cannot perform security scan."
            ))
