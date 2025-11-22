"""
Conditional routing logic for ASR LangGraph
"""
from graph.state import ASRState
from config.config import THRESHOLD_ORDER


def should_continue_remediation(state: ASRState) -> str:
    """Decide whether to continue remediation or advance"""
    
    # Check if all thresholds completed for current phase
    current_threshold_idx = THRESHOLD_ORDER.index(state['current_threshold'])
    
    if current_threshold_idx < len(THRESHOLD_ORDER) - 1:
        # More thresholds to process in this phase
        return "advance_threshold"
    else:
        # All thresholds done, move to next phase
        return "advance_phase"


def should_continue_phases(state: ASRState) -> str:
    """Decide whether to continue to next phase or finalize"""
    
    # After advance_phase is called, we've already moved to the next phase
    # Check if we should scan the new phase or if all phases are done
    
    if state['workflow_complete']:
        # All phases done
        return "generate_reports"
    else:
        # New phase started, need to scan it
        return "scan_and_analyze"