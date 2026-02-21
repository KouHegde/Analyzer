import argparse
import sys
from datetime import datetime, timezone
from analyzer.models import Report

from analyzer.analyzers.static_analysis import ASTAnalyzer, BanditSecurityAnalyzer
from analyzer.analyzers.data_leak import DataLeakAnalyzer
from analyzer.analyzers.spec_analysis import SpecAnalyzer, QualityAnalyzer
from analyzer.analyzers.base import BaseAnalyzer
from analyzer.analyzers.graph_analysis import ObjectGraphAnalyzer
from analyzer.profiling.runtime import Profiler
import subprocess
import sys

def run_analysis(target_path: str, spec_path: str = None, run_profile: bool = False, entry_point: str = None) -> Report:
    """Orchestrates the analysis process."""
    # Initialize report
    report = Report(
        target_name=target_path,
        timestamp=datetime.now(timezone.utc).isoformat()
    )
    
    analyzers: list[BaseAnalyzer] = [
        ASTAnalyzer(),
        BanditSecurityAnalyzer(),
        DataLeakAnalyzer(),
        ObjectGraphAnalyzer(entry_point=entry_point),
        SpecAnalyzer(spec_path=spec_path),
        QualityAnalyzer()
    ]
    
    for analyzer in analyzers:
        analyzer.analyze(target_path, report)
        
    if run_profile and target_path.endswith('.py'):
        # Attempt to profile the script execution
        profiler = Profiler()
        def _run_script():
            subprocess.run([sys.executable, target_path], capture_output=True)
            
        _, metrics = profiler.profile_function(_run_script)
        report.profiling = metrics
    
    return report

def main():
    parser = argparse.ArgumentParser(description="Agent Analyzer: Validate, profile, and secure AI agents.")
    parser.add_argument("target", help="Path to the agent source code or executable")
    parser.add_argument("--spec", help="Path to the expected AgentSpec JSON file", default=None)
    parser.add_argument("--entry-point", help="Specific script name to scope the Object Graph analysis to (e.g. main.py)", default=None)
    parser.add_argument("--format", choices=["json", "html"], default="json", help="Output report format")
    parser.add_argument("--output", help="Path to save the report", default=None)
    parser.add_argument("--profile", action="store_true", help="Run the target and profile its execution")
    
    args = parser.parse_args()
    
    try:
        print(f"Analyzing {args.target}...")
        report = run_analysis(args.target, args.spec, args.profile, args.entry_point)
        
        if args.format == "json":
            output_content = report.to_json()
        else:
            # HTML formatting not yet implemented
            from analyzer.reporting.formatter import HTMLFormatter
            output_content = HTMLFormatter.format(report)
        
        if args.output:
            with open(args.output, "w") as f:
                f.write(output_content)
            print(f"Report saved to {args.output}")
        else:
            print(output_content)
            
    except Exception as e:
        print(f"Error during analysis: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
