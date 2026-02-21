import os
import re
from analyzer.models import Report, DataLeakFinding
from analyzer.analyzers.base import BaseAnalyzer

class DataLeakAnalyzer(BaseAnalyzer):
    """Scans code for potential secrets or PII leaks."""
    
    # Very basic regexes for demonstration
    PATTERNS = {
        "AWS_KEY": r"(?i)AKIA[0-9A-Z]{16}",
        "Generic_Secret_or_API_Key": r"(?i)(api[_-]?key|secret[_-]?key|password|token)[\s:=]+['\"][a-zA-Z0-9_\-\.]{10,}['\"]",
        "OpenAI_Key": r"sk-[a-zA-Z0-9]{48}"
    }

    def analyze(self, target_path: str, report: Report) -> None:
        files_to_check = []
        if os.path.isfile(target_path):
            files_to_check.append(target_path)
        else:
            for root, _, files in os.walk(target_path):
                for f in files:
                    if f.endswith('.py') or f.endswith('.json') or f.endswith('.yaml'):
                        files_to_check.append(os.path.join(root, f))
                        
        compiled_patterns = {name: re.compile(pat) for name, pat in self.PATTERNS.items()}

        for file_path in files_to_check:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, 1):
                        for pattern_name, regex in compiled_patterns.items():
                            if regex.search(line):
                                report.data_leak_findings.append(DataLeakFinding(
                                    rule_id="LEAK_001",
                                    severity="HIGH",
                                    description=f"Potential {pattern_name} leak detected",
                                    file=file_path,
                                    line=line_num,
                                    pattern_matched=pattern_name
                                ))
            except Exception:
                pass # Skip files we can't read
