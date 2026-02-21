import json
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

class FindingBase(BaseModel):
    """Base class for any analysis finding."""
    rule_id: str
    severity: str # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    description: str
    file: Optional[str] = None
    line: Optional[int] = None
    
class SecurityFinding(FindingBase):
    """Finding related to security vulnerabilities."""
    cwe: Optional[str] = None

class DataLeakFinding(FindingBase):
    """Finding related to potential data leaks."""
    pattern_matched: str

class SpecFinding(FindingBase):
    """Finding related to specification mismatch."""
    expected: Any = None
    actual: Any = None

class GraphNode(BaseModel):
    """A node in the object mental map."""
    id: str
    label: str
    group: str # e.g. "Agent", "Tool", "Model", "Data"

class GraphEdge(BaseModel):
    """A relationship between nodes in the mental map."""
    source: str
    target: str
    label: Optional[str] = None

class ProfilingMetrics(BaseModel):
    """Runtime profiling metrics."""
    max_memory_mb: float = 0.0
    avg_cpu_percent: float = 0.0
    execution_time_sec: float = 0.0

class Report(BaseModel):
    """Comprehensive analysis report."""
    target_name: str
    timestamp: str
    security_findings: List[SecurityFinding] = Field(default_factory=list)
    data_leak_findings: List[DataLeakFinding] = Field(default_factory=list)
    spec_findings: List[SpecFinding] = Field(default_factory=list)
    graph_nodes: List[GraphNode] = Field(default_factory=list)
    graph_edges: List[GraphEdge] = Field(default_factory=list)
    profiling: Optional[ProfilingMetrics] = None
    
    def to_json(self) -> str:
        return self.model_dump_json(indent=2)

class AgentSpec(BaseModel):
    """Expected specification of the agent."""
    name: str
    version: str
    required_tools: List[str] = Field(default_factory=list)
    env_vars: List[str] = Field(default_factory=list)
    model_config: ConfigDict = ConfigDict(extra='allow')
