"""
State definition for ASR LangGraph workflow
"""
from typing import TypedDict, List, Dict, Any, Annotated
from datetime import datetime
import operator

class ASRState(TypedDict):
    """Global state for ASR workflow"""
    
    # Current phase tracking
    current_phase: str  # 'dependency', 'secret', 'code'
    current_cycle: int
    current_threshold: str  # 'small_scale', 'medium_scale', 'large_scale'
    
    # Vulnerability data
    current_vulnerabilities: List[Dict[str, Any]]
    initial_total: int
    phase_1_total: int
    phase_2_new: int
    phase_3_new: int
    
    # Scan results tracking
    scan_results: Annotated[List[Dict[str, Any]], operator.add]
    
    # Metrics for reporting
    metrics: Dict[str, Any]
    
    # Execution metadata
    start_time: datetime
    end_time: datetime
    total_fixed: int
    final_count: int
    
    # Control flow
    scan_types: List[str]  # Active scan types for current phase
    thresholds_completed: List[str]
    phases_completed: List[str]
    
    # Error tracking
    errors: Annotated[List[str], operator.add]
    
    # Success flag
    workflow_complete: bool