"""
LangGraph nodes for ASR workflow
"""
from datetime import datetime
from typing import Dict, Any
from graph.state import ASRState
from agents.scanner.scanner_agent import ScannerAgent
from agents.analyzer.analyzer_agent import AnalyzerAgent
from agents.fixer.fixer_agent import FixerAgent
from agents.reporter.reporter_agent import ReporterAgent
from config.config import THRESHOLDS, THRESHOLD_ORDER
from utils.logger import logger
from utils.helpers import print_section_header, print_subsection, calculate_reduction_percentage
from utils.integration_metrics import integration_tracker

# Initialize agents (singleton pattern)
scanner = ScannerAgent()
analyzer = AnalyzerAgent()
fixer = FixerAgent()
reporter = ReporterAgent()


def initialize_workflow(state: ASRState) -> ASRState:
    """Initialize the ASR workflow"""
    print_section_header("ASR 2.0 - AGENTIC SECURITY REMEDIATOR")
    print(f" Initialization complete")
    print(f" Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    logger.info("ASR initialized via LangGraph")
    
    state['start_time'] = datetime.now()
    state['current_phase'] = 'dependency'
    state['current_cycle'] = 0
    state['current_threshold'] = THRESHOLD_ORDER[0]
    state['scan_types'] = ['dependency']
    state['thresholds_completed'] = []
    state['phases_completed'] = []
    state['scan_results'] = []
    state['errors'] = []
    state['total_fixed'] = 0
    state['workflow_complete'] = False
    state['metrics'] = {
        'phases': [],
        'vulnerability_counts': [],
        'reduction_percentages': []
    }
    
    print_section_header("AUTOMATED VULNERABILITY REMEDIATION")
    
    return state


def scan_and_analyze(state: ASRState) -> ASRState:
    """Scan for vulnerabilities and analyze results"""
    
    # Determine phase message
    phase_messages = {
        'dependency': 'PHASE 1: DEPENDENCY VULNERABILITIES',
        'secret': 'PHASE 2: SECRET EXPOSURES',
        'code': 'PHASE 3: CODE-LEVEL VULNERABILITIES'
    }
    
    # Check if this is the FIRST scan of this phase
    # A phase is "new" if it's not in phases_completed yet
    is_new_phase = state['current_phase'] not in state['phases_completed']
    
    # Check if we've ALREADY captured the initial count for this phase
    phase_already_counted = False
    if state['current_phase'] == 'secret' and 'phase_2_new' in state:
        phase_already_counted = True
    elif state['current_phase'] == 'code' and 'phase_3_new' in state:
        phase_already_counted = True
    
    # Print phase header ONLY on first scan of new phase
    if is_new_phase and not phase_already_counted:
        print_section_header(phase_messages[state['current_phase']])
        
        if state['current_phase'] == 'dependency':
            print(" Scanning dependencies...")
        elif state['current_phase'] == 'secret':
            print_subsection("Continuous Monitoring - Secrets")
            print(" Scanning for credential exposures...")
        elif state['current_phase'] == 'code':
            print_subsection("Continuous Monitoring - Code Analysis")
            print(" Deep scanning for code-level security issues...")
    
    # Perform scans based on active scan types
    all_vulns = []
    
    try:
        if 'dependency' in state['scan_types']:
            dep_scan = scanner.scan_dependencies()
            if dep_scan:
                dep_vulns = analyzer.extract_dependency_vulnerabilities(dep_scan)
                all_vulns.extend(dep_vulns)
                
                # Track Scanner → Analyzer interaction
                integration_tracker.log_interaction(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    data_type='dependency_scan',
                    data_size=len(dep_vulns),
                    success=True
                )
                
                # Track data quality
                quality_score = 1.0 if len(dep_vulns) > 0 else 0.5
                integration_tracker.log_data_handoff(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    handoff_type='dependency_vulnerabilities',
                    quality_score=quality_score
                )
        
        if 'secret' in state['scan_types']:
            sec_scan = scanner.scan_secrets()
            if sec_scan:
                sec_vulns = analyzer.extract_secret_vulnerabilities(sec_scan)
                all_vulns.extend(sec_vulns)
                
                # Track Scanner → Analyzer interaction
                integration_tracker.log_interaction(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    data_type='secret_scan',
                    data_size=len(sec_vulns),
                    success=True
                )
                
                quality_score = 1.0 if len(sec_vulns) > 0 else 0.5
                integration_tracker.log_data_handoff(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    handoff_type='secret_vulnerabilities',
                    quality_score=quality_score
                )
        
        if 'code' in state['scan_types']:
            code_scan = scanner.scan_code()
            if code_scan:
                code_vulns = analyzer.extract_code_vulnerabilities(code_scan)
                all_vulns.extend(code_vulns)
                
                # Track Scanner → Analyzer interaction
                integration_tracker.log_interaction(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    data_type='code_scan',
                    data_size=len(code_vulns),
                    success=True
                )
                
                quality_score = 1.0 if len(code_vulns) > 0 else 0.5
                integration_tracker.log_data_handoff(
                    from_agent='Scanner',
                    to_agent='Analyzer',
                    handoff_type='code_vulnerabilities',
                    quality_score=quality_score
                )
        
        state['current_vulnerabilities'] = all_vulns
        
        # Track initial counts per phase - ONLY ONCE per phase
        if state['current_phase'] == 'dependency' and state.get('initial_total', 0) == 0:
            state['initial_total'] = len(all_vulns)
            state['phase_1_total'] = len(all_vulns)
            print(f"\n Total dependency vulnerabilities: {state['initial_total']}")
        
        elif state['current_phase'] == 'secret' and 'phase_2_new' not in state:
            # Count secrets found in this FIRST scan of Phase 2
            current_secrets = len([v for v in all_vulns if v['type'] == 'secret'])
            state['phase_2_new'] = current_secrets
            
            total_vulns = len(all_vulns)
            
            if current_secrets > 0:
                print(f"\n  {current_secrets} new secret exposure(s) detected!")
                print(f" Total vulnerabilities: {total_vulns}")
            else:
                print(f"\n No secrets detected")
                print(f" Total vulnerabilities: {total_vulns}")
        
        elif state['current_phase'] == 'code' and 'phase_3_new' not in state:
            # Count code issues found in this FIRST scan of Phase 3
            current_code = len([v for v in all_vulns if v['type'] == 'code'])
            state['phase_3_new'] = current_code
            
            total_vulns = len(all_vulns)
            
            if current_code > 0:
                print(f"\n  {current_code} new code-level issue(s) detected!")
                print(f" Total vulnerabilities: {total_vulns}")
                
                # Show code vulnerability breakdown
                code_vulns = [v for v in all_vulns if v['type'] == 'code']
                code_severities = {}
                for v in code_vulns:
                    sev = v.get('severity', 'UNKNOWN')
                    code_severities[sev] = code_severities.get(sev, 0) + 1
                
                print(f"\n   Code Vulnerability Breakdown:")
                for sev, count in sorted(code_severities.items(), reverse=True):
                    print(f"      {sev}: {count}")
            else:
                print(f"\n No code-level issues detected")
                print(f" Total vulnerabilities: {total_vulns}")
        
    except Exception as e:
        logger.error(f"Scan error: {str(e)}")
        state['errors'].append(f"Scan error: {str(e)}")
    
    return state


def remediate_vulnerabilities(state: ASRState) -> ASRState:
    """Apply fixes for vulnerabilities above threshold"""
    
    state['current_cycle'] += 1
    
    # Print remediation header if first cycle of phase
    if state['current_cycle'] in [1, 4, 7]:  # Cycles 1, 4, 7 are start of each phase
        phase_num = (state['current_cycle'] - 1) // 3 + 1
        print_section_header(f"REMEDIATION PHASE {phase_num}")
    
    print_subsection(f"Remediation Cycle {state['current_cycle']}")
    
    before_count = len(state['current_vulnerabilities'])
    
    if before_count == 0:
        print(" No vulnerabilities remaining")
        reporter.add_scan_result(
            f"Cycle {state['current_cycle']}", 
            state['current_threshold'], 
            0, 
            0
        )
        return state
    
    # Filter by threshold
    ranked = analyzer.rank_by_cvss(state['current_vulnerabilities'])
    threshold_score = THRESHOLDS[state['current_threshold']] * 10
    targeted = [v for v in ranked if v['cvss_score'] >= threshold_score]
    
    if not targeted:
        print(f" No vulnerabilities above threshold {threshold_score}")
        reporter.add_scan_result(
            f"Cycle {state['current_cycle']}", 
            state['current_threshold'], 
            before_count, 
            before_count
        )
        return state
    
    print(f"\n {len(targeted)} vulnerabilities selected (CVSS ≥ {threshold_score})")

    # Track Analyzer → Fixer decision dependency
    integration_tracker.log_decision_dependency(
        dependent_agent='Fixer',
        depends_on_agent='Analyzer',
        decision_type='vulnerability_prioritization'
    )
    
    # Track Analyzer → Fixer interaction
    integration_tracker.log_interaction(
        from_agent='Analyzer',
        to_agent='Fixer',
        data_type='prioritized_vulnerabilities',
        data_size=len(targeted),
        success=len(targeted) > 0
    )
    
    # Calculate quality score
    quality_score = 0.9 if targeted else 0.5
    integration_tracker.log_data_handoff(
        from_agent='Analyzer',
        to_agent='Fixer',
        handoff_type='ranked_vulnerabilities',
        quality_score=quality_score
    )
    
    # Show breakdown by type
    dep_count = len([v for v in targeted if v['type'] == 'dependency'])
    sec_count = len([v for v in targeted if v['type'] == 'secret'])
    code_count = len([v for v in targeted if v['type'] == 'code'])
    
    if dep_count > 0:
        print(f"    Dependencies: {dep_count}")
    if sec_count > 0:
        print(f"    Secrets: {sec_count}")
    if code_count > 0:
        print(f"    Code Issues: {code_count}")
    
    # Group vulnerabilities by type
    dep_vulns = [v for v in targeted if v['type'] == 'dependency']
    secret_vulns = [v for v in targeted if v['type'] == 'secret']
    code_vulns = [v for v in targeted if v['type'] == 'code']
    
    # Apply fixes
    try:
        if dep_vulns:
            fixer.fix_dependency_vulnerabilities(dep_vulns)
            # Track Fixer → Scanner interaction
            integration_tracker.log_interaction(
                from_agent='Fixer',
                to_agent='Scanner',
                data_type='dependency_fixes_applied',
                data_size=len(dep_vulns),
                success=True
            )
        
        if secret_vulns:
            fixer.fix_secret_vulnerabilities(secret_vulns)
            # Track Fixer → Scanner interaction
            integration_tracker.log_interaction(
                from_agent='Fixer',
                to_agent='Scanner',
                data_type='secret_fixes_applied',
                data_size=len(secret_vulns),
                success=True
            )
        
        if code_vulns:
            print(f"\n Fixing {len(code_vulns)} code-level vulnerabilities with LLM...")
            fixer.fix_code_vulnerabilities(code_vulns)
            # Track Fixer → Scanner interaction
            integration_tracker.log_interaction(
                from_agent='Fixer',
                to_agent='Scanner',
                data_type='code_fixes_applied',
                data_size=len(code_vulns),
                success=True
            )
        
        # Rescan to verify fixes
        integration_tracker.log_decision_dependency(
            dependent_agent='Scanner',
            depends_on_agent='Fixer',
            decision_type='rescan_after_fix'
        )
        
        state = scan_and_analyze(state)
        
        after_count = len(state['current_vulnerabilities'])
        
        reporter.add_scan_result(
            f"Cycle {state['current_cycle']}", 
            state['current_threshold'], 
            before_count, 
            after_count
        )
        
        reduction_pct = calculate_reduction_percentage(before_count, after_count)
        print(f"\n Cycle complete: {before_count} → {after_count}")
        print(f"   Fixed: {before_count - after_count} | Reduction: {reduction_pct}%")
        
        state['total_fixed'] += (before_count - after_count)
        
    except Exception as e:
        logger.error(f"Remediation error: {str(e)}")
        state['errors'].append(f"Remediation error: {str(e)}")
    
    return state


def advance_threshold(state: ASRState) -> ASRState:
    """Move to next threshold in current phase"""
    
    current_idx = THRESHOLD_ORDER.index(state['current_threshold'])
    
    if current_idx < len(THRESHOLD_ORDER) - 1:
        state['current_threshold'] = THRESHOLD_ORDER[current_idx + 1]
    else:
        # All thresholds completed for this phase
        state['thresholds_completed'].append(state['current_phase'])
        state['current_threshold'] = THRESHOLD_ORDER[0]  # Reset for next phase
    
    return state


def advance_phase(state: ASRState) -> ASRState:
    """Move to next scanning phase"""
    
    state['phases_completed'].append(state['current_phase'])
    
    # IMPORTANT: Reset threshold to start from beginning for new phase
    state['current_threshold'] = THRESHOLD_ORDER[0]  # Reset to 'small_scale'
    
    if state['current_phase'] == 'dependency':
        state['current_phase'] = 'secret'
        state['scan_types'] = ['dependency', 'secret']
        
    elif state['current_phase'] == 'secret':
        state['current_phase'] = 'code'
        state['scan_types'] = ['dependency', 'secret', 'code']
        
    elif state['current_phase'] == 'code':
        # All phases complete
        state['workflow_complete'] = True
    
    return state


def generate_reports(state: ASRState) -> ASRState:
    """Generate final reports and visualizations"""
    
    print_section_header("GENERATING REPORTS")
    
    try:
        # Calculate actual totals to pass to reporter
        phase_2_new = state.get('phase_2_new', 0)
        phase_3_new = state.get('phase_3_new', 0)
        initial_total = state.get('initial_total', 0)
        
        total_initial = initial_total + max(0, phase_2_new) + max(0, phase_3_new)
        final_count = len(state['current_vulnerabilities'])
        # Track Reporter dependencies on other agents
        integration_tracker.log_decision_dependency(
            dependent_agent='Reporter',
            depends_on_agent='Scanner',
            decision_type='vulnerability_counts'
        )
        
        integration_tracker.log_decision_dependency(
            dependent_agent='Reporter',
            depends_on_agent='Analyzer',
            decision_type='vulnerability_analysis'
        )
        
        integration_tracker.log_decision_dependency(
            dependent_agent='Reporter',
            depends_on_agent='Fixer',
            decision_type='remediation_results'
        )
        
        # Pass the actual totals to reporter for correct summary
        reporter.actual_initial_total = total_initial
        reporter.actual_final_total = final_count

        # Track data aggregation to Reporter
        integration_tracker.log_interaction(
            from_agent='Scanner',
            to_agent='Reporter',
            data_type='scan_results',
            data_size=len(state.get('scan_results', [])),
            success=True
        )
        
        integration_tracker.log_interaction(
            from_agent='Analyzer',
            to_agent='Reporter',
            data_type='analysis_results',
            data_size=total_initial,
            success=True
        )
        
        integration_tracker.log_interaction(
            from_agent='Fixer',
            to_agent='Reporter',
            data_type='fix_results',
            data_size=state.get('total_fixed', 0),
            success=True
        )
        
        reporter.generate_all_reports()
        
        # ========== INTEGRATION TRACKING (NEW) ==========
        try:
            print("\n" + "="*60)
            print(" GENERATING INTEGRATION ANALYSIS")
            print("="*60)
            
            # Generate integration reports
            integration_tracker.generate_interaction_graph()
            integration_tracker.generate_data_flow_diagram()
            integration_tracker.generate_integration_report()
            integration_tracker.save_metrics()

            # Generate comparison with other multi-agent systems
            print("\n" + "="*60)
            print(" GENERATING MULTI-AGENT SYSTEM COMPARISON")
            print("="*60)
            
            from utils.integration_comparison import comparison_framework
            
            # Get integration scores
            integration_scores = integration_tracker.calculate_integration_score()
            
            # Update ASR scores in comparison
            comparison_framework.update_asr_scores(integration_scores)
            
            # Generate comparison visualizations
            comparison_framework.generate_comparison_chart()
            comparison_framework.generate_overall_comparison()
            comparison_framework.generate_comparison_report()
            
            print("\n Integration analysis complete")
            
        except Exception as integration_error:
            print(f" Integration analysis skipped: {str(integration_error)}")
            logger.warning(f"Integration tracking error: {str(integration_error)}")
            # Main workflow continues unaffected
        # ========== END INTEGRATION TRACKING ==========
        
    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        state['errors'].append(f"Report generation error: {str(e)}")
    
    return state


def finalize_workflow(state: ASRState) -> ASRState:
    """Finalize workflow and print summary"""
    
    state['end_time'] = datetime.now()
    state['final_count'] = len(state['current_vulnerabilities'])
    
    duration = (state['end_time'] - state['start_time']).total_seconds()
    
    # Calculate totals correctly
    phase_2_new = state.get('phase_2_new', 0)
    phase_3_new = state.get('phase_3_new', 0)
    
    # Ensure we're using the correct initial total
    initial_total = state.get('initial_total', 0)
    
    # Total initial vulnerabilities = initial dependency scan + new secrets + new code issues
    total_initial = initial_total + max(0, phase_2_new) + max(0, phase_3_new)
    
    # Total fixed = total initial - final remaining
    total_fixed = total_initial - state['final_count']
    
    # Calculate reduction percentage
    reduction_pct = calculate_reduction_percentage(total_initial, state['final_count'])
    
    print_section_header("REMEDIATION COMPLETE")
    print(f"  Duration: {duration:.2f} seconds")
    print(f"\n VULNERABILITY SUMMARY:")
    print(f"   Initial (Phase 1): {initial_total} dependencies")
    print(f"   Added (Phase 2):   {max(0, phase_2_new)} secrets")
    print(f"   Added (Phase 3):   {max(0, phase_3_new)} code issues")
    print(f"   ─────────────────────────────────")
    print(f"   Total Initial:     {total_initial}")
    print(f"   Final Remaining:   {state['final_count']}")
    print(f"   Total Fixed:       {total_fixed}")
    print(f"    Overall Reduction: {reduction_pct}%")
    print(f"\n Reports saved to: {reporter.reports_dir}\n")
    
    logger.info(f"ASR complete via LangGraph. Total reduction: {reduction_pct}%")
    
    if state['errors']:
        print(f"\n  {len(state['errors'])} errors occurred during execution:")
        for error in state['errors']:
            print(f"   - {error}")
    
    return state