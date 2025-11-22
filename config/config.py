import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
TEST_PROJECT_PATH = BASE_DIR / "test_project"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
REPORTS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Scanning configuration
SCAN_CONFIG = {
    "dependency_scan": {
        "enabled": True,
        "tool": "trivy",
        "output_format": "json"
    },
    "secret_scan": {
        "enabled": True,
        "tool": "trivy",
        "output_format": "json"
    },
    "code_scan": {
        "enabled": True,
        "tool": "semgrep",
        "output_format": "json"
    }
}

# CVSS Thresholds for different company scales
THRESHOLDS = {
    "small_scale": 0.7,   # CVSS >= 7.0
    "medium_scale": 0.5,  # CVSS >= 5.0
    "large_scale": 0.3    # CVSS >= 3.0
}

# Threshold iteration order
THRESHOLD_ORDER = ["small_scale", "medium_scale", "large_scale"]

# LLM Configuration for code fixes
LLM_CONFIG = {
    "model": "deepseek-coder:latest",
    "base_url": "http://localhost:11434",
    "temperature": 0.1,
    "max_tokens": 2000
}

# NVD API Configuration
NVD_CONFIG = {
    "api_key": None,  # Optional: Add your NVD API key for higher rate limits
    "base_url": "https://services.nvd.nist.gov/rest/json/cves/2.0"
}

# Target vulnerability reduction percentage
TARGET_REDUCTION = 0.80  # 80% reduction target

# Scan phases
SCAN_PHASES = [
    {
        "name": "dependency",
        "display_name": "Dependency Vulnerabilities",
        "scan_type": "vuln"
    },
    {
        "name": "secret",
        "display_name": "Secret Exposures",
        "scan_type": "secret"
    },
    {
        "name": "code",
        "display_name": "Code-Level Vulnerabilities",
        "scan_type": "semgrep"
    }
]

# File patterns to scan for secrets
SECRET_PATTERNS = [
    "*.env",
    "*.config",
    "*.yml",
    "*.yaml",
    "*.json",
    "*.js",
    "*.ts"
]

# Logging configuration
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": LOGS_DIR / "asr.log"
}

print(f" Configuration loaded successfully")
print(f" Test Project Path: {TEST_PROJECT_PATH}")
print(f" Reports Directory: {REPORTS_DIR}")
print(f" Logs Directory: {LOGS_DIR}")