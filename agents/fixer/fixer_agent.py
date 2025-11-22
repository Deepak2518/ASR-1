import json
import re
import os
import shutil
from pathlib import Path
from datetime import datetime
import subprocess
from config.config import TEST_PROJECT_PATH, REPORTS_DIR, LLM_CONFIG, TARGET_REDUCTION
import ollama

class FixerAgent:
    """Agent responsible for generating and applying fixes for vulnerabilities"""
    
    def __init__(self):
        self.test_project_path = TEST_PROJECT_PATH
        self.reports_dir = REPORTS_DIR
        self.fixed_count = 0
        self.failed_count = 0
        self.fix_log = []
        
    def fix_dependency_vulnerabilities(self, vulnerabilities, dry_run=False):
        """Fix dependency vulnerabilities by updating package.json"""
        print("\n" + "="*60)
        print(" FIXING DEPENDENCY VULNERABILITIES")
        print("="*60)
        
        if not vulnerabilities:
            print(" No vulnerabilities to fix")
            return {'fixed': 0, 'failed': 0}
        
        package_json_path = self.test_project_path / "package.json"
        
        if not package_json_path.exists():
            print(f" package.json not found at {package_json_path}")
            return {'fixed': 0, 'failed': len(vulnerabilities)}
        
        # Backup package.json
        backup_path = package_json_path.parent / f"package.json.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy(package_json_path, backup_path)
        print(f" Backup created: {backup_path.name}")
        
        # Load package.json
        with open(package_json_path, 'r', encoding='utf-8-sig') as f:
            package_data = json.load(f)
        
        dependencies = package_data.get('dependencies', {})
        fixed = 0
        failed = 0
        
        # Group vulnerabilities by package
        vuln_by_package = {}
        for vuln in vulnerabilities:
            pkg = vuln.get('package')
            if pkg not in vuln_by_package:
                vuln_by_package[pkg] = []
            vuln_by_package[pkg].append(vuln)
        
        print(f"\n Processing {len(vuln_by_package)} unique packages...")
        
        for pkg_name, pkg_vulns in vuln_by_package.items():
            if pkg_name not in dependencies:
                print(f" {pkg_name}: Not found in dependencies")
                failed += len(pkg_vulns)
                continue
            
            # Get the fixed version (take first available)
            fixed_version = None
            for vuln in pkg_vulns:
                fv = vuln.get('fixed_version')
                if fv and fv != 'N/A' and not fv.startswith('<'):
                    # Parse version if multiple versions available
                    if ',' in fv:
                        versions = [v.strip() for v in fv.split(',')]
                        fixed_version = versions[0]  # Take first recommended version
                    else:
                        fixed_version = fv
                    break
            
            if fixed_version:
                current_version = dependencies[pkg_name]
                dependencies[pkg_name] = fixed_version
                
                print(f" {pkg_name}: {current_version} → {fixed_version}")
                
                self.fix_log.append({
                    'type': 'dependency',
                    'package': pkg_name,
                    'from_version': current_version,
                    'to_version': fixed_version,
                    'vulnerabilities_fixed': len(pkg_vulns),
                    'cvss_scores': [v['cvss_score'] for v in pkg_vulns]
                })
                
                fixed += len(pkg_vulns)
            else:
                print(f" {pkg_name}: No fixed version available")
                failed += len(pkg_vulns)
        
        if not dry_run and fixed > 0:
            # Save updated package.json
            package_data['dependencies'] = dependencies
            with open(package_json_path, 'w', encoding='utf-8') as f:
                json.dump(package_data, f, indent=2)
            
            print(f"\n Updated package.json saved")
            
            # Run npm install to update lock file
            print(f"\n Updating package-lock.json...")
            try:
                npm_cmd = r"C:\Program Files\nodejs\npm.cmd"
                result = subprocess.run(
                    [npm_cmd, 'install', '--package-lock-only'],
                    cwd=self.test_project_path,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    shell=True
                )
                if result.returncode == 0:
                    print(" package-lock.json updated successfully")
                else:
                    print(" Warning: npm install had issues, but continuing...")
            except Exception as e:
                print(f" Could not update lock file: {str(e)}")
        
        print(f"\n Results: {fixed} fixed, {failed} failed")
        self.fixed_count += fixed
        self.failed_count += failed
        
        return {'fixed': fixed, 'failed': failed}
    
    def fix_secret_vulnerabilities(self, vulnerabilities, dry_run=False):
        """Fix secret vulnerabilities by masking them"""
        print("\n" + "="*60)
        print(" FIXING SECRET EXPOSURES")
        print("="*60)
        
        if not vulnerabilities:
            print(" No vulnerabilities to fix")
            return {'fixed': 0, 'failed': 0}
        
        # EXCLUDE test files from secret fixing
        original_count = len(vulnerabilities)
        vulnerabilities = [
            v for v in vulnerabilities 
            if 'vulnerable_code.js' not in v.get('target', '')
        ]
        
        excluded_count = original_count - len(vulnerabilities)
        if excluded_count > 0:
            print(f"  Excluded {excluded_count} secret(s) in test files")
        
        if not vulnerabilities:
            print(" No vulnerabilities to fix (only test files)")
            return {'fixed': 0, 'failed': 0}
        
        fixed = 0
        failed = 0
        
        # Group by file
        secrets_by_file = {}
        for vuln in vulnerabilities:
            file_path = vuln.get('target', '')
            if '.backup_' in file_path:
                continue
            if file_path not in secrets_by_file:
                secrets_by_file[file_path] = []
            secrets_by_file[file_path].append(vuln)
        
        if not secrets_by_file:
            return {'fixed': 0, 'failed': 0}
        
        print(f"\n Processing {len(secrets_by_file)} files...")
        
        for rel_path, file_secrets in secrets_by_file.items():
            full_path = self.test_project_path / rel_path
            
            if not full_path.exists():
                failed += len(file_secrets)
                continue
            
            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                modified = False
                new_lines = []
                
                for line in lines:
                    if '=' in line and not line.strip().startswith('#'):
                        # Check if any secret match is in this line
                        should_redact = False
                        for secret in file_secrets:
                            category = secret.get('category', '')
                            if 'github' in category.lower() or 'stripe' in category.lower():
                                should_redact = True
                                break
                        
                        if should_redact:
                            key = line.split('=')[0]
                            new_lines.append(f"{key}=***REDACTED***\n")
                            modified = True
                        else:
                            new_lines.append(line)
                    else:
                        new_lines.append(line)
                
                if modified and not dry_run:
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.writelines(new_lines)
                    
                    print(f" {rel_path}: Masked {len(file_secrets)} secrets")
                    fixed += len(file_secrets)
                    
                    self.fix_log.append({
                        'type': 'secret',
                        'file': rel_path,
                        'secrets_fixed': len(file_secrets),
                        'cvss_scores': [v['cvss_score'] for v in file_secrets]
                    })
                elif not modified:
                    print(f" {rel_path}: No modifications needed")
                    
            except Exception as e:
                print(f" {rel_path}: {str(e)}")
                failed += len(file_secrets)
        
        print(f"\n Results: {fixed} fixed, {failed} failed")
        self.fixed_count += fixed
        self.failed_count += failed
        
        return {'fixed': fixed, 'failed': failed}
    
    def fix_code_vulnerabilities(self, vulnerabilities, dry_run=False):
        """Fix code-level vulnerabilities using LLM"""
        print("\n" + "="*60)
        print(" FIXING CODE-LEVEL VULNERABILITIES WITH LLM")
        print("="*60)
        
        if not vulnerabilities:
            print(" No vulnerabilities to fix")
            return {'fixed': 0, 'failed': 0}
        
        print(f" Using LLM: {LLM_CONFIG['model']}")
        print(f" Target: {len(vulnerabilities)} vulnerabilities")
        
        fixed = 0
        failed = 0
        
        # Group by file
        vulns_by_file = {}
        for vuln in vulnerabilities:
            file_path = vuln.get('path', '')
            if file_path not in vulns_by_file:
                vulns_by_file[file_path] = []
            vulns_by_file[file_path].append(vuln)
        
        print(f"\n Processing {len(vulns_by_file)} file(s)...")
        
        for rel_path, file_vulns in vulns_by_file.items():
            full_path = self.test_project_path / rel_path
            
            if not full_path.exists():
                print(f" {rel_path}: File not found")
                failed += len(file_vulns)
                continue
            
            print(f"\n {rel_path}")
            print(f"   Issues: {len(file_vulns)}")
            
            # Backup file
            backup_path = full_path.parent / f"{full_path.name}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            try:
                shutil.copy(full_path, backup_path)
                print(f"    Backup: {backup_path.name}")
                
                # Read file
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    original_code = f.read()
                
                # Generate fix using LLM
                print(f"    Generating secure fix...")
                fixed_code = self._generate_code_fix_with_llm(
                    original_code, 
                    file_vulns, 
                    rel_path
                )
                
                if fixed_code and fixed_code != original_code:
                    if not dry_run:
                        with open(full_path, 'w', encoding='utf-8') as f:
                            f.write(fixed_code)
                        
                        print(f"    Fixed {len(file_vulns)} issue(s)")
                        fixed += len(file_vulns)
                        
                        self.fix_log.append({
                            'type': 'code',
                            'file': rel_path,
                            'vulnerabilities_fixed': len(file_vulns),
                            'cvss_scores': [v['cvss_score'] for v in file_vulns],
                            'backup': str(backup_path)
                        })
                    else:
                        print(f"    [DRY RUN] Would fix {len(file_vulns)} issue(s)")
                        fixed += len(file_vulns)
                else:
                    print(f"    Could not generate valid fix")
                    failed += len(file_vulns)
                        
            except Exception as e:
                print(f"    Error: {str(e)}")
                failed += len(file_vulns)
        
        print(f"\n Results: {fixed} fixed, {failed} failed")
        self.fixed_count += fixed
        self.failed_count += failed
        
        return {'fixed': fixed, 'failed': failed}
    
    def _generate_code_fix_with_llm(self, code, vulnerabilities, file_path):
        """Use Ollama LLM to generate secure code fixes"""
        
        vuln_descriptions = "\n".join([
            f"- Line {v.get('line')}: {v.get('description')} (Severity: {v.get('severity')}, CVSS: {v.get('cvss_score')})"
            for v in vulnerabilities
        ])
        
        prompt = f"""You are a JavaScript code fixing assistant. Fix ONLY the security vulnerabilities listed below.

    File: {file_path}

    Vulnerabilities to fix:
    {vuln_descriptions}

    Original Code:
    {code}

    CRITICAL INSTRUCTIONS:
    1. Return ONLY valid JavaScript code
    2. Fix the listed security vulnerabilities
    3. Keep ALL other functionality unchanged
    4. DO NOT write explanations, apologies, or suggestions
    5. DO NOT use markdown code blocks
    6. DO NOT say "I cannot" or "I'm sorry"
    7. Return the complete fixed code immediately

    Fixed Code (JavaScript only):"""
        
        try:
            print(f"        Calling LLM...")
            
            import ollama
            
            response = ollama.chat(
                model=LLM_CONFIG['model'],
                messages=[{
                    'role': 'system',
                    'content': 'You are a code fixing assistant. You ONLY output valid code, never explanations.'
                }, {
                    'role': 'user',
                    'content': prompt
                }],
                options={
                    'temperature': 0.1,
                    'num_predict': LLM_CONFIG['max_tokens']
                }
            )
            
            fixed_code = response['message']['content'].strip()
            
            # Check if LLM returned an apology/explanation instead of code
            if any(phrase in fixed_code.lower()[:200] for phrase in ["i'm sorry", "i cannot", "as an ai", "i don't have access"]):
                print(f"        LLM returned explanation instead of code, skipping...")
                return None
            
            # Extract code from markdown if present
            if '```' in fixed_code:
                import re
                code_blocks = re.findall(r'```(?:javascript|js)?\s*\n(.*?)\n```', fixed_code, re.DOTALL | re.IGNORECASE)
                if code_blocks:
                    fixed_code = code_blocks[0].strip()
                else:
                    fixed_code = re.sub(r'```\w*\n?', '', fixed_code).strip()
            
            # Validate it's actual code
            if not any(fixed_code.startswith(pattern) for pattern in ['const ', 'var ', 'let ', 'function ', 'class ', '//', '/*', 'module.', 'exports', 'require(', 'router.']):
                print(f"        LLM output doesn't look like valid code, skipping...")
                return None
            
            print(f"        LLM response received ({len(fixed_code)} chars)")
            return fixed_code
            
        except Exception as e:
            print(f"        LLM error: {str(e)}")
            return None
    
    def save_fix_report(self, phase, threshold):
        """Save fix report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"fix_report_{phase}_{threshold}_{timestamp}.json"
        output_file = self.reports_dir / filename
        
        report_data = {
            'timestamp': timestamp,
            'phase': phase,
            'threshold': threshold,
            'total_fixed': self.fixed_count,
            'total_failed': self.failed_count,
            'fixes': self.fix_log
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n Fix report saved to: {output_file}")
        return output_file

# Test the fixer
if __name__ == "__main__":
    fixer = FixerAgent()
    print("\n Testing Fixer Agent...")
    print(" Fixer Agent initialized successfully")
    print("   Ready to fix dependency, secret, and code vulnerabilities")