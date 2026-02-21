from abc import ABC, abstractmethod
from typing import Optional
from analyzer.models import Report

class BaseAnalyzer(ABC):
    """Base interface for all analyzers."""
    
    @abstractmethod
    def analyze(self, target_path: str, report: Report) -> None:
        """
        Analyze the target and append findings to the report.
        
        Args:
            target_path: Path to the agent source code or executable.
            report: The Report object to update.
        """
        pass
