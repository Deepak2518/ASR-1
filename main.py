"""
ASR 2.0 - Final Working Version with Code-Level Vulnerability Support
"""

import sys
from pathlib import Path
from datetime import datetime
from config.config import THRESHOLDS
from agents.scanner.scanner_agent import ScannerAgent
from agents.analyzer.analyzer_agent import AnalyzerAgent
from agents.fixer.fixer_agent import FixerAgent
from agents.reporter.reporter_agent import ReporterAgent
from utils.logger import logger
from utils.helpers import print_section_header, print_subsection, calculate_reduction_percentage

class ASROrchestrator:
    
    def __init__(self):
        self.scanner = ScannerAgent()
        self.analyzer = AnalyzerAgent()
        self.fixer = FixerAgent()
        self.reporter = ReporterAgent()
        
        self.current_vulnerabilities = []
        self.initial_total = 0
        self.cycle_num = 0
        
        print_section_header("ASR 2.0 - AGENTIC SECURITY REMEDIATOR")
        print(f"🚀 Initialization complete")
        print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        logger.info("ASR initialized")
    
    def scan_and_extract(self, scan_types=['dependency']):
        """Scan and extract vulnerabilities"""
        all_vulns = []
        
        if 'dependency' in scan_types:
            dep_scan = self.scanner.scan_dependencies()
            if dep_scan:
                all_vulns.extend(self.analyzer.extract_dependency_vulnerabilities(dep_scan))
        
        if 'secret' in scan_types:
            sec_scan = self.scanner.scan_secrets()
            if sec_scan:
                all_vulns.extend(self.analyzer.extract_secret_vulnerabilities(sec_scan))
        
        if 'code' in scan_types:
            code_scan = self.scanner.scan_code()
            if code_scan:
                all_vulns.extend(self.analyzer.extract_code_vulnerabilities(code_scan))
        
        return all_vulns
    
    def fix_and_verify(self, targeted_vulns, scan_types):
        """Fix vulnerabilities and verify by rescanning"""
        # Group by type
        dep_vulns = [v for v in targeted_vulns if v['type'] == 'dependency']
        secret_vulns = [v for v in targeted_vulns if v['type'] == 'secret']
        code_vulns = [v for v in targeted_vulns if v['type'] == 'code']
        
        # Fix dependencies
        if dep_vulns:
            self.fixer.fix_dependency_vulnerabilities(dep_vulns)
        
        # Fix secrets
        if secret_vulns:
            self.fixer.fix_secret_vulnerabilities(secret_vulns)
        
        # Fix code vulnerabilities using LLM
        if code_vulns:
            print(f"\n🤖 Fixing {len(code_vulns)} code-level vulnerabilities with LLM...")
            self.fixer.fix_code_vulnerabilities(code_vulns)
        
        # Rescan to get actual current state
        return self.scan_and_extract(scan_types)
    
    def remediation_cycle(self, threshold_name, threshold_value, scan_types):
        """Single remediation cycle"""
        self.cycle_num += 1
        print_subsection(f"Remediation Cycle {self.cycle_num}")
        
        before_count = len(self.current_vulnerabilities)
        
        if before_count == 0:
            print("✅ No vulnerabilities remaining")
            self.reporter.add_scan_result(f"Cycle {self.cycle_num}", threshold_name, 0, 0)
            return 0
        
        # Filter by threshold
        ranked = self.analyzer.rank_by_cvss(self.current_vulnerabilities)
        threshold_score = threshold_value * 10
        targeted = [v for v in ranked if v['cvss_score'] >= threshold_score]
        
        if not targeted:
            print(f"✅ No vulnerabilities above threshold {threshold_score}")
            self.reporter.add_scan_result(f"Cycle {self.cycle_num}", threshold_name, before_count, before_count)
            return before_count
        
        print(f"\n🎯 {len(targeted)} vulnerabilities selected (CVSS ≥ {threshold_score})")
        
        # Show breakdown by type
        dep_count = len([v for v in targeted if v['type'] == 'dependency'])
        sec_count = len([v for v in targeted if v['type'] == 'secret'])
        code_count = len([v for v in targeted if v['type'] == 'code'])
        
        if dep_count > 0:
            print(f"   📦 Dependencies: {dep_count}")
        if sec_count > 0:
            print(f"   🔐 Secrets: {sec_count}")
        if code_count > 0:
            print(f"   💻 Code Issues: {code_count}")
        
        # Fix and rescan
        self.current_vulnerabilities = self.fix_and_verify(targeted, scan_types)
        after_count = len(self.current_vulnerabilities)
        
        self.reporter.add_scan_result(f"Cycle {self.cycle_num}", threshold_name, before_count, after_count)
        
        reduction_pct = calculate_reduction_percentage(before_count, after_count)
        print(f"\n✅ Cycle complete: {before_count} → {after_count}")
        print(f"   Fixed: {before_count - after_count} | Reduction: {reduction_pct}%")
        
        return after_count
    
    def run_all_phases(self):
        """Execute complete workflow"""
        print_section_header("AUTOMATED VULNERABILITY REMEDIATION")
        start_time = datetime.now()
        
        # Phase 1: Dependencies only
        print_section_header("PHASE 1: DEPENDENCY VULNERABILITIES")
        print("🔍 Scanning dependencies...")
        self.current_vulnerabilities = self.scan_and_extract(['dependency'])
        self.initial_total = len(self.current_vulnerabilities)
        print(f"\n📊 Total dependency vulnerabilities: {self.initial_total}")
        
        print_section_header("REMEDIATION PHASE 1")
        self.remediation_cycle("small_scale", THRESHOLDS["small_scale"], ['dependency'])
        self.remediation_cycle("medium_scale", THRESHOLDS["medium_scale"], ['dependency'])
        self.remediation_cycle("large_scale", THRESHOLDS["large_scale"], ['dependency'])
        
        phase1_remaining = len(self.current_vulnerabilities)
        
        # Phase 2: Add secrets
        print_section_header("PHASE 2: SECRET EXPOSURES")
        print_subsection("Continuous Monitoring - Secrets")
        print("🔍 Scanning for credential exposures...")
        
        before_secrets = len(self.current_vulnerabilities)
        self.current_vulnerabilities = self.scan_and_extract(['dependency', 'secret'])
        after_secrets = len(self.current_vulnerabilities)
        new_secrets = after_secrets - before_secrets
        
        if new_secrets > 0:
            print(f"\n⚠️  {new_secrets} new secret exposure(s) detected!")
            print(f"📊 Total vulnerabilities: {after_secrets}")
        else:
            print(f"\n✅ No secrets detected")
            print(f"📊 Total vulnerabilities: {after_secrets}")
        
        print_section_header("REMEDIATION PHASE 2")
        self.remediation_cycle("small_scale", THRESHOLDS["small_scale"], ['dependency', 'secret'])
        self.remediation_cycle("medium_scale", THRESHOLDS["medium_scale"], ['dependency', 'secret'])
        self.remediation_cycle("large_scale", THRESHOLDS["large_scale"], ['dependency', 'secret'])
        
        phase2_remaining = len(self.current_vulnerabilities)
        
        # Phase 3: Add code vulnerabilities
        print_section_header("PHASE 3: CODE-LEVEL VULNERABILITIES")
        print_subsection("Continuous Monitoring - Code Analysis")
        print("🔍 Deep scanning for code-level security issues...")
        
        before_code = len(self.current_vulnerabilities)
        self.current_vulnerabilities = self.scan_and_extract(['dependency', 'secret', 'code'])
        after_code = len(self.current_vulnerabilities)
        new_code = after_code - before_code
        
        if new_code > 0:
            print(f"\n⚠️  {new_code} new code-level issue(s) detected!")
            print(f"📊 Total vulnerabilities: {after_code}")
            
            # Show code vulnerability breakdown
            code_vulns = [v for v in self.current_vulnerabilities if v['type'] == 'code']
            code_severities = {}
            for v in code_vulns:
                sev = v.get('severity', 'UNKNOWN')
                code_severities[sev] = code_severities.get(sev, 0) + 1
            
            print(f"\n   Code Vulnerability Breakdown:")
            for sev, count in sorted(code_severities.items(), reverse=True):
                print(f"      {sev}: {count}")
        else:
            print(f"\n✅ No code-level issues detected")
            print(f"📊 Total vulnerabilities: {after_code}")
        
        print_section_header("REMEDIATION PHASE 3")
        self.remediation_cycle("small_scale", THRESHOLDS["small_scale"], ['dependency', 'secret', 'code'])
        self.remediation_cycle("medium_scale", THRESHOLDS["medium_scale"], ['dependency', 'secret', 'code'])
        self.remediation_cycle("large_scale", THRESHOLDS["large_scale"], ['dependency', 'secret', 'code'])
        
        final_count = len(self.current_vulnerabilities)
        
        # Reports
        print_section_header("GENERATING REPORTS")
        self.reporter.generate_all_reports()
        
        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        total_fixed = self.initial_total + new_secrets + new_code - final_count
        
        # Calculate overall reduction from initial scan
        initial_all = self.initial_total + new_secrets + new_code
        reduction_pct = calculate_reduction_percentage(initial_all, final_count)
        
        print_section_header("REMEDIATION COMPLETE")
        print(f"⏱️  Duration: {duration:.2f} seconds")
        print(f"\n📊 VULNERABILITY SUMMARY:")
        print(f"   Initial (Phase 1): {self.initial_total} dependencies")
        print(f"   Added (Phase 2):   {new_secrets} secrets")
        print(f"   Added (Phase 3):   {new_code} code issues")
        print(f"   ─────────────────────────────────")
        print(f"   Total Initial:     {initial_all}")
        print(f"   Final Remaining:   {final_count}")
        print(f"   Total Fixed:       {total_fixed}")
        print(f"   ✅ Overall Reduction: {reduction_pct}%")
        print(f"\n📁 Reports saved to: {self.reporter.reports_dir}\n")
        
        logger.info(f"ASR complete. Total reduction: {reduction_pct}%")

def main():
    try:
        orchestrator = ASROrchestrator()
        orchestrator.run_all_phases()
        return 0
    except KeyboardInterrupt:
        print("\n⚠️ Interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())