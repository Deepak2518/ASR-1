import json
import re
from datetime import datetime
from pathlib import Path
from config.config import THRESHOLDS, THRESHOLD_ORDER, REPORTS_DIR
import time

class AnalyzerAgent:
    """Agent responsible for analyzing and ranking vulnerabilities by CVSS scores"""
    
    def __init__(self):
        self.reports_dir = REPORTS_DIR
        self.vulnerabilities = []
        self.ranked_vulnerabilities = {}
        
    def extract_dependency_vulnerabilities(self, scan_data):
        """Extract dependency vulnerabilities with CVSS scores from Trivy results"""
        print("\n" + "="*60)
        print(" ANALYZING DEPENDENCY VULNERABILITIES")
        print("="*60)
        
        vulnerabilities = []
        
        if not scan_data or 'Results' not in scan_data:
            print(" No scan data available")
            return vulnerabilities
        
        for result in scan_data.get('Results', []):
            target = result.get('Target', 'unknown')
            
            for vuln in result.get('Vulnerabilities', []):
                vuln_id = vuln.get('VulnerabilityID', 'N/A')
                pkg_name = vuln.get('PkgName', 'N/A')
                installed_version = vuln.get('InstalledVersion', 'N/A')
                fixed_version = vuln.get('FixedVersion', 'N/A')
                severity = vuln.get('Severity', 'UNKNOWN')
                
                # Get CVSS score (V3 preferred, fallback to V2)
                cvss_score = 0.0
                if 'CVSS' in vuln:
                    cvss_data = vuln['CVSS']
                    if 'nvd' in cvss_data and 'V3Score' in cvss_data['nvd']:
                        cvss_score = cvss_data['nvd']['V3Score']
                    elif 'redhat' in cvss_data and 'V3Score' in cvss_data['redhat']:
                        cvss_score = cvss_data['redhat']['V3Score']
                    elif 'nvd' in cvss_data and 'V2Score' in cvss_data['nvd']:
                        cvss_score = cvss_data['nvd']['V2Score']
                
                # If no CVSS found, estimate from severity
                if cvss_score == 0.0:
                    cvss_score = self._estimate_cvss_from_severity(severity)
                
                vulnerabilities.append({
                    'id': vuln_id,
                    'type': 'dependency',
                    'package': pkg_name,
                    'installed_version': installed_version,
                    'fixed_version': fixed_version,
                    'severity': severity,
                    'cvss_score': cvss_score,
                    'description': vuln.get('Description', vuln.get('Title', 'No description')),
                    'target': target
                })
        
        print(f" Extracted {len(vulnerabilities)} dependency vulnerabilities")
        return vulnerabilities
    
    def extract_secret_vulnerabilities(self, scan_data):
        """Extract secret vulnerabilities from Trivy results"""
        print("\n" + "="*60)
        print(" ANALYZING SECRET EXPOSURES")
        print("="*60)
        
        vulnerabilities = []
        
        if not scan_data or 'Results' not in scan_data:
            print(" No scan data available")
            return vulnerabilities
        
        for result in scan_data.get('Results', []):
            target = result.get('Target', 'unknown')
            
            for secret in result.get('Secrets', []):
                rule_id = secret.get('RuleID', 'N/A')
                category = secret.get('Category', 'Secret')
                severity = secret.get('Severity', 'HIGH')
                title = secret.get('Title', 'Exposed Secret')
                
                # Estimate CVSS for secrets
                cvss_score = self._estimate_cvss_from_severity(severity)
                
                vulnerabilities.append({
                    'id': rule_id,
                    'type': 'secret',
                    'category': category,
                    'severity': severity,
                    'cvss_score': cvss_score,
                    'description': title,
                    'target': target,
                    'match': secret.get('Match', '***'),
                    'start_line': secret.get('StartLine', 0),
                    'end_line': secret.get('EndLine', 0)
                })
        
        print(f" Extracted {len(vulnerabilities)} secret exposures")
        return vulnerabilities
    
    def extract_code_vulnerabilities(self, scan_data):
        """Extract code-level vulnerabilities from Semgrep results"""
        print("\n" + "="*60)
        print(" ANALYZING CODE-LEVEL VULNERABILITIES")
        print("="*60)
        
        vulnerabilities = []
        
        if not scan_data or 'results' not in scan_data:
            print(" No scan data available")
            return vulnerabilities
        
        for result in scan_data.get('results', []):
            rule_id = result.get('check_id', 'N/A')
            path = result.get('path', 'unknown')
            
            # Extract severity from metadata
            metadata = result.get('extra', {}).get('metadata', {})
            severity = metadata.get('severity', 'WARNING').upper()
            
            # Get CWE or security category for CVSS estimation
            cwe = metadata.get('cwe', [])
            category = metadata.get('category', 'security')
            
            # Estimate CVSS score
            cvss_score = self._estimate_cvss_from_code_metadata(severity, category, cwe)
            
            vulnerabilities.append({
                'id': rule_id,
                'type': 'code',
                'path': path,
                'line': result.get('start', {}).get('line', 0),
                'severity': severity,
                'cvss_score': cvss_score,
                'description': result.get('extra', {}).get('message', 'Code vulnerability detected'),
                'code_snippet': result.get('extra', {}).get('lines', ''),
                'category': category,
                'cwe': cwe
            })
        
        print(f" Extracted {len(vulnerabilities)} code-level vulnerabilities")
        return vulnerabilities
    
    def _estimate_cvss_from_severity(self, severity):
        """Estimate CVSS score based on severity level"""
        severity_map = {
            'CRITICAL': 9.5,
            'HIGH': 7.5,
            'MEDIUM': 5.5,
            'LOW': 3.5,
            'WARNING': 4.0,
            'ERROR': 7.0,
            'INFO': 2.0,
            'UNKNOWN': 5.0
        }
        return severity_map.get(severity.upper(), 5.0)
    
    def _estimate_cvss_from_code_metadata(self, severity, category, cwe_list):
        """Estimate CVSS score for code vulnerabilities based on metadata"""
        base_score = self._estimate_cvss_from_severity(severity)
        
        # Adjust based on category
        high_risk_categories = ['security', 'injection', 'xss', 'sqli', 'command-injection']
        if any(cat in category.lower() for cat in high_risk_categories):
            base_score = min(base_score + 1.0, 10.0)
        
        # Adjust based on CWE (dangerous CWEs get higher scores)
        dangerous_cwes = ['CWE-79', 'CWE-89', 'CWE-78', 'CWE-94', 'CWE-95', 'CWE-611']
        if any(cwe in str(cwe_list) for cwe in dangerous_cwes):
            base_score = min(base_score + 1.5, 10.0)
        
        return round(base_score, 1)
    
    def rank_by_cvss(self, vulnerabilities):
        """Rank vulnerabilities by CVSS score in descending order"""
        print("\n Ranking vulnerabilities by CVSS score...")
        
        sorted_vulns = sorted(vulnerabilities, key=lambda x: x['cvss_score'], reverse=True)
        
        print(f" Ranked {len(sorted_vulns)} vulnerabilities")
        
        if sorted_vulns:
            print(f"    CVSS Range: {sorted_vulns[0]['cvss_score']} (highest) → {sorted_vulns[-1]['cvss_score']} (lowest)")
        
        return sorted_vulns
    
    def filter_by_threshold(self, vulnerabilities, threshold_name):
        """Filter vulnerabilities by CVSS threshold"""
        threshold_value = THRESHOLDS[threshold_name]
        threshold_score = threshold_value * 10  # Convert to 0-10 scale
        
        filtered = [v for v in vulnerabilities if v['cvss_score'] >= threshold_score]
        
        print(f"\n Threshold: {threshold_name.replace('_', ' ').upper()} (CVSS >= {threshold_score})")
        print(f"   Found {len(filtered)} vulnerabilities above threshold")
        
        return filtered
    
    def get_vulnerability_summary(self, vulnerabilities):
        """Generate summary statistics for vulnerabilities"""
        if not vulnerabilities:
            return {
                'total': 0,
                'by_severity': {},
                'by_type': {},
                'avg_cvss': 0.0
            }
        
        by_severity = {}
        by_type = {}
        total_cvss = 0.0
        
        for vuln in vulnerabilities:
            # Count by severity
            severity = vuln.get('severity', 'UNKNOWN')
            by_severity[severity] = by_severity.get(severity, 0) + 1
            
            # Count by type
            vuln_type = vuln.get('type', 'unknown')
            by_type[vuln_type] = by_type.get(vuln_type, 0) + 1
            
            # Sum CVSS
            total_cvss += vuln.get('cvss_score', 0.0)
        
        return {
            'total': len(vulnerabilities),
            'by_severity': by_severity,
            'by_type': by_type,
            'avg_cvss': round(total_cvss / len(vulnerabilities), 2)
        }
    
    def save_analysis(self, vulnerabilities, phase, threshold=None):
        """Save analyzed vulnerabilities to JSON report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if threshold:
            filename = f"analysis_{phase}_{threshold}_{timestamp}.json"
        else:
            filename = f"analysis_{phase}_{timestamp}.json"
        
        output_file = self.reports_dir / filename
        
        summary = self.get_vulnerability_summary(vulnerabilities)
        
        analysis_data = {
            'timestamp': timestamp,
            'phase': phase,
            'threshold': threshold,
            'summary': summary,
            'vulnerabilities': vulnerabilities
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, indent=2)
        
        print(f" Analysis saved to: {output_file}")
        return output_file

# Test the analyzer
if __name__ == "__main__":
    analyzer = AnalyzerAgent()
    print("\n Testing Analyzer Agent...")
    
    # Load the latest dependency scan
    scan_files = sorted(Path(REPORTS_DIR).glob("dependency_scan_*.json"))
    if scan_files:
        latest_scan = scan_files[-1]
        print(f"\n Loading: {latest_scan.name}")
        
        with open(latest_scan, 'r', encoding='utf-8') as f:
            scan_data = json.load(f)
        
        # Extract and analyze
        vulns = analyzer.extract_dependency_vulnerabilities(scan_data)
        ranked = analyzer.rank_by_cvss(vulns)
        
        # Show summary
        summary = analyzer.get_vulnerability_summary(ranked)
        print("\n" + "="*60)
        print(" VULNERABILITY SUMMARY")
        print("="*60)
        print(f"Total: {summary['total']}")
        print(f"Average CVSS: {summary['avg_cvss']}")
        print(f"By Severity: {summary['by_severity']}")
        
        # Filter by thresholds
        for threshold in THRESHOLD_ORDER:
            filtered = analyzer.filter_by_threshold(ranked, threshold)
        
        # Save analysis
        analyzer.save_analysis(ranked, 'dependency')
        
        print("\n Analysis complete!")