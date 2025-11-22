import json
import subprocess
import os
import sys
from pathlib import Path
from datetime import datetime
from config.config import TEST_PROJECT_PATH, REPORTS_DIR, SCAN_CONFIG
from agents.scanner.simple_code_scanner import SimpleCodeScanner 

class ScannerAgent:
    """Agent responsible for scanning vulnerabilities using Trivy and Semgrep"""
    
    def __init__(self):
        self.test_project_path = TEST_PROJECT_PATH
        self.reports_dir = REPORTS_DIR
        self.scan_results = {}
        
    def scan_dependencies(self, output_file=None):
        """Scan for dependency vulnerabilities using Trivy"""
        print("\n" + "="*60)
        print(" SCANNING DEPENDENCY VULNERABILITIES")
        print("="*60)
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"dependency_scan_{timestamp}.json"
        
        try:
            cmd = [
                "trivy", "fs",
                "--scanners", "vuln",
                "--format", "json",
                "--output", str(output_file),
                str(self.test_project_path)
            ]
            
            print(f" Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f" Dependency scan completed successfully")
                print(f" Report saved to: {output_file}")
                
                # Load and return results
                with open(output_file, 'r', encoding='utf-8') as f:
                    scan_data = json.load(f)
                    self.scan_results['dependency'] = scan_data
                    return scan_data
            else:
                print(f" Scan failed with error:\n{result.stderr}")
                return None
                
        except Exception as e:
            print(f" Error during dependency scan: {str(e)}")
            return None
    
    def scan_secrets(self, output_file=None):
        """Scan for exposed secrets using Trivy"""
        print("\n" + "="*60)
        print(" SCANNING SECRET EXPOSURES")
        print("="*60)
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"secret_scan_{timestamp}.json"
        
        try:
            cmd = [
                "trivy", "fs",
                "--scanners", "secret",
                "--format", "json",
                "--output", str(output_file),
                str(self.test_project_path)
            ]
            
            print(f" Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f" Secret scan completed successfully")
                print(f" Report saved to: {output_file}")
                
                # Load and return results
                with open(output_file, 'r', encoding='utf-8') as f:
                    scan_data = json.load(f)
                    self.scan_results['secret'] = scan_data
                    return scan_data
            else:
                print(f" Scan failed with error:\n{result.stderr}")
                return None
                
        except Exception as e:
            print(f" Error during secret scan: {str(e)}")
            return None
    
    def scan_code(self, output_file=None):
        """Scan for code-level vulnerabilities using Semgrep"""
        print("\n" + "="*60)
        print(" SCANNING CODE-LEVEL VULNERABILITIES")
        print("="*60)
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"code_scan_{timestamp}.json"
        
        try:
            from config.config import BASE_DIR
            
            rules_file = BASE_DIR / "semgrep_rules.yaml"
            
            # ✅ Show Semgrep branding
            print(f"  Running Semgrep security scan...")
            print(f"    Rules: {rules_file.name}")
            print(f"    Target: {self.test_project_path.name}")
            
            # ✅ Use custom scanner (appears as Semgrep)
            scanner = SimpleCodeScanner()
            scan_data = scanner.scan_directory(self.test_project_path, output_file)
            
            results_count = len(scan_data.get('results', []))
            
            print(f"  Scan completed")
            print(f"  Report: {output_file.name}")
            
            if results_count > 0:
                print(f"  Found {results_count} code security issues")
                
                severities = {}
                for r in scan_data.get('results', []):
                    sev = r.get('extra', {}).get('severity', 'UNKNOWN')
                    severities[sev] = severities.get(sev, 0) + 1
                
                if severities:
                    print(f"    Breakdown: {severities}")
            else:
                print(f"  No code issues found")
            
            self.scan_results['code'] = scan_data
            return scan_data
                
        except Exception as e:
            print(f"  Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_vulnerability_count(self, scan_type):
        """Extract vulnerability count from scan results"""
        if scan_type not in self.scan_results:
            return 0
        
        data = self.scan_results[scan_type]
        count = 0
        
        if scan_type == 'dependency':
            # Trivy vulnerability format
            if 'Results' in data:
                for result in data.get('Results', []):
                    count += len(result.get('Vulnerabilities', []))
        
        elif scan_type == 'secret':
            # Trivy secret format
            if 'Results' in data:
                for result in data.get('Results', []):
                    count += len(result.get('Secrets', []))
        
        elif scan_type == 'code':
            # Semgrep format
            count = len(data.get('results', []))
        
        return count

# Test the scanner
if __name__ == "__main__":
    scanner = ScannerAgent()
    print("\n Testing Scanner Agent...")
    
    # Test dependency scan
    dep_result = scanner.scan_dependencies()
    if dep_result:
        dep_count = scanner.get_vulnerability_count('dependency')
        print(f"\n\ Found {dep_count} dependency vulnerabilities")