"""
ASR 2.0 - LangGraph Implementation
Single button execution of the entire vulnerability remediation workflow
"""
import sys
from datetime import datetime
from graph.workflow import asr_graph
from graph.state import ASRState
from utils.logger import logger

def main():
    """
    Main entry point for ASR LangGraph workflow
    Execute the entire remediation process with one command
    """
    try:
        # Initialize state
        initial_state: ASRState = {
            'current_phase': '',
            'current_cycle': 0,
            'current_threshold': '',
            'current_vulnerabilities': [],
            'initial_total': 0,
            'phase_1_total': 0,
            'scan_results': [],
            'metrics': {},
            'start_time': datetime.now(),
            'end_time': datetime.now(),
            'total_fixed': 0,
            'final_count': 0,
            'scan_types': [],
            'thresholds_completed': [],
            'phases_completed': [],
            'errors': [],
            'workflow_complete': False
        }
        
        # Execute workflow
        logger.info("Starting ASR LangGraph workflow")
        final_state = asr_graph.invoke(initial_state)
        
        # Return success
        return 0
        
    except KeyboardInterrupt:
        print("\n Interrupted by user")
        logger.warning("Workflow interrupted by user")
        return 1
        
    except Exception as e:
        print(f"\n Error: {str(e)}")
        logger.error(f"Workflow error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())