"""
LangGraph workflow construction for ASR
"""
from langgraph.graph import StateGraph, END
from graph.state import ASRState
from graph.nodes import (
    initialize_workflow,
    scan_and_analyze,
    remediate_vulnerabilities,
    advance_threshold,
    advance_phase,
    generate_reports,
    finalize_workflow
)
from graph.edges import (
    should_continue_remediation,
    should_continue_phases
)


def create_asr_workflow() -> StateGraph:
    """Create and compile the ASR LangGraph workflow"""
    
    # Create graph
    workflow = StateGraph(ASRState)
    
    # Add nodes
    workflow.add_node("initialize", initialize_workflow)
    workflow.add_node("scan_and_analyze", scan_and_analyze)
    workflow.add_node("remediate", remediate_vulnerabilities)
    workflow.add_node("advance_threshold", advance_threshold)
    workflow.add_node("advance_phase", advance_phase)
    workflow.add_node("generate_reports", generate_reports)
    workflow.add_node("finalize", finalize_workflow)
    
    # Set entry point
    workflow.set_entry_point("initialize")
    
    # Add edges
    workflow.add_edge("initialize", "scan_and_analyze")
    workflow.add_edge("scan_and_analyze", "remediate")
    
    # Conditional: after remediation, decide next step
    workflow.add_conditional_edges(
        "remediate",
        should_continue_remediation,
        {
            "advance_threshold": "advance_threshold",
            "advance_phase": "advance_phase"
        }
    )
    
    # After advancing threshold, continue remediation
    workflow.add_edge("advance_threshold", "remediate")
    
    # After advancing phase, check if we should continue or finish
    workflow.add_conditional_edges(
        "advance_phase",
        should_continue_phases,
        {
            "scan_and_analyze": "scan_and_analyze",
            "generate_reports": "generate_reports",
            "remediate": "remediate"
        }
    )
    
    # After generating reports, finalize
    workflow.add_edge("generate_reports", "finalize")
    
    # End workflow
    workflow.add_edge("finalize", END)
    
    # Compile with increased recursion limit
    return workflow.compile(
        checkpointer=None,
        interrupt_before=None,
        interrupt_after=None,
        debug=False
    )


# Create the compiled workflow
asr_graph = create_asr_workflow()