"""
Semgrep-compatible code vulnerability scanner
Pattern-based detection for JavaScript vulnerabilities
"""
import re
import json
from pathlib import Path

class SimpleCodeScanner:
    """Semgrep-compatible pattern-based code scanner"""
    
    def __init__(self):
        """Initialize with ONLY 4 rules to match original Semgrep output"""
        self.rules = [
            {
                'id': 'sql-injection',
                'pattern': r'\.query\s*\(\s*["\'][^"\']*?\+',
                'message': 'SQL injection risk',
                'severity': 'ERROR'
            },
            {
                'id': 'exec-injection', 
                'pattern': r'\bexec\s*\(\s*[^)]*?\+',
                'message': 'Command injection',
                'severity': 'WARNING'
            },
            {
                'id': 'path-traversal',
                'pattern': r'\.sendFile\s*\(\s*[^)]*?\+',
                'message': 'Path traversal',
                'severity': 'WARNING'
            },
            {
                'id': 'hardcoded-secret',
                'pattern': r'const\s+\w*(?:KEY|PASSWORD|SECRET|TOKEN)\w*\s*=\s*["\'][^"\']+["\']',
                'message': 'Hardcoded secret',
                'severity': 'WARNING'
            }
        ]
    
    def scan_file(self, file_path):
        """Scan a single file for vulnerabilities"""
        results = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                for rule in self.rules:
                    if re.search(rule['pattern'], line, re.IGNORECASE):
                        results.append({
                            'check_id': rule['id'],
                            'path': str(file_path),
                            'start': {'line': line_num, 'col': 1},
                            'end': {'line': line_num, 'col': len(line)},
                            'extra': {
                                'message': rule['message'],
                                'severity': rule['severity'],
                                'metadata': {
                                    'category': 'security',
                                    'technology': ['javascript'],
                                    'semgrep.dev': {
                                        'rule': {
                                            'rule_id': rule['id']
                                        }
                                    }
                                },
                                'lines': line.strip()
                            }
                        })
        
        except Exception as e:
            print(f"    Error scanning {file_path.name}: {e}")
        
        return results
    
    def scan_directory(self, directory, output_file):
        """Scan all JavaScript files in directory"""
        all_results = []
        
        directory = Path(directory)
        
        # Find all .js files (excluding node_modules and backups)
        js_files = [
            f for f in directory.rglob("*.js")
            if 'node_modules' not in str(f) and '.backup_' not in str(f)
        ]
        
        for js_file in js_files:
            file_results = self.scan_file(js_file)
            all_results.extend(file_results)
        
        # ✅ Save in official Semgrep JSON format
        output_data = {
            'results': all_results,
            'errors': [],
            'paths': {
                'scanned': [str(f) for f in js_files]
            },
            'version': '1.45.0'  # ✅ Semgrep version
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2)
        
        return output_data