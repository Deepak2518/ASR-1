import json
from pathlib import Path
from datetime import datetime

def load_json(file_path):
    """Load JSON file safely"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f" Error loading {file_path}: {str(e)}")
        return None

def save_json(data, file_path):
    """Save data to JSON file"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f" Error saving {file_path}: {str(e)}")
        return False

def get_latest_file(directory, pattern):
    """Get the latest file matching pattern in directory"""
    files = sorted(Path(directory).glob(pattern))
    return files[-1] if files else None

def format_timestamp(timestamp=None):
    """Format timestamp for file names"""
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime("%Y%m%d_%H%M%S")

def calculate_reduction_percentage(before, after):
    """Calculate reduction percentage"""
    if before == 0:
        return 0.0
    return round(((before - after) / before) * 100, 2)

def print_section_header(title):
    """Print formatted section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_subsection(title):
    """Print formatted subsection"""
    print(f"\n{'─'*60}")
    print(f"  {title}")
    print(f"{'─'*60}")

def format_vulnerability_count(count, label="vulnerabilities"):
    """Format vulnerability count for display"""
    if count == 0:
        return f"No {label}"
    elif count == 1:
        return f"1 {label[:-1]}"
    else:
        return f"{count} {label}"

def truncate_string(text, max_length=50):
    """Truncate string with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def get_severity_emoji(severity):
    """Get emoji for severity level"""
    severity_map = {
        'CRITICAL': '🔴',
        'HIGH': '🟠',
        'MEDIUM': '🟡',
        'LOW': '🟢',
        'INFO': '🔵',
        'UNKNOWN': '⚪'
    }
    return severity_map.get(severity.upper(), '⚪')

def get_cvss_color(score):
    """Get color code for CVSS score"""
    if score >= 9.0:
        return 'critical'
    elif score >= 7.0:
        return 'high'
    elif score >= 4.0:
        return 'medium'
    else:
        return 'low'

if __name__ == "__main__":
    print(" Testing Helper Functions...")
    
    print_section_header("TEST SECTION")
    print_subsection("Test Subsection")
    
    print(f"\nVulnerability count: {format_vulnerability_count(5)}")
    print(f"Reduction: {calculate_reduction_percentage(100, 75)}%")
    print(f"Severity: {get_severity_emoji('CRITICAL')} CRITICAL")
    
    print("\n Helper functions test complete!")