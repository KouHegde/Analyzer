import os
import json
from jinja2 import Environment, FileSystemLoader
from analyzer.models import Report

class HTMLFormatter:
    """Generates an HTML report from a Report object."""
    
    @staticmethod
    def format(report: Report) -> str:
        # Get path to templates dir
        current_dir = os.path.dirname(os.path.abspath(__file__))
        templates_dir = os.path.join(current_dir, 'templates')
        
        env = Environment(loader=FileSystemLoader(templates_dir))
        template = env.get_template('report.html')
        
        # We pass JSON strings to JS for Chart.js rendering
        metrics_json = json.dumps(report.profiling.model_dump() if report.profiling else {})
        
        # Count severities for charting
        severities = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
        all_findings = report.security_findings + report.data_leak_findings + report.spec_findings
        for f in all_findings:
            if f.severity in severities:
                severities[f.severity] += 1
                
        severities_json = json.dumps(list(severities.values()))
        
        # We pass graph data for Vis-Network
        nodes_json = json.dumps([n.model_dump() for n in report.graph_nodes])
        edges_json = json.dumps([e.model_dump() for e in report.graph_edges])
        
        html_out = template.render(
            report=report,
            metrics_json=metrics_json,
            severities_json=severities_json,
            nodes_json=nodes_json,
            edges_json=edges_json
        )
        return html_out
