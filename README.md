# ASR - Agentic Security Remediator

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0.3-green.svg)](https://github.com/langchain-ai/langgraph)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Integration Score](https://img.shields.io/badge/Integration%20Score-98.27%25-brightgreen.svg)](README.md)

> **A Multi-Agent AI System for Automated Security Vulnerability Detection and Remediation**

ASR 2.0 is an intelligent, autonomous security remediation system that uses **four specialized AI agents** orchestrated via **LangGraph** to automatically detect, prioritize, and fix security vulnerabilities in software projects. The system achieved a **77.19% vulnerability reduction** with a **98.27% integration quality score**, outperforming existing multi-agent systems like CrewAI, MetaGPT, CAMEL, and AutoGPT.

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Project Results](#-project-results)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation & Setup](#-installation--setup)
- [Usage](#-usage)
- [How It Works](#-how-it-works)
- [Agent Details](#-agent-details)
- [Reports & Visualizations](#-reports--visualizations)
- [Multi-Agent Integration Analysis](#-multi-agent-integration-analysis)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Future Enhancements](#-future-enhancements)
- [Contributing](#-contributing)

---

## ✨ Features

### Core Capabilities
- 🔍 **Multi-Layer Security Scanning**
  - Dependency vulnerability detection (via Trivy)
  - Secret/credential exposure detection (via Trivy)
  - Code-level vulnerability analysis (via Semgrep)

- 🤖 **Intelligent Multi-Agent System**
  - **Scanner Agent**: Automated vulnerability discovery
  - **Analyzer Agent**: CVSS-based prioritization
  - **Fixer Agent**: Automated remediation with LLM support
  - **Reporter Agent**: Comprehensive reporting and visualization

- 🔄 **Adaptive Remediation Workflow**
  - Three-phase vulnerability remediation (Dependency → Secrets → Code)
  - Three-scale thresholds (Critical → High → Medium)
  - Continuous re-scanning loop for fix verification
  - Adaptive workflow based on scan results

- 📊 **Advanced Analytics**
  - Real-time vulnerability trend tracking
  - Multi-agent integration quality metrics
  - Comparison with other multi-agent systems
  - Comprehensive visual reports

---

## 🏗 Architecture

### System Design

ASR  uses a **state machine architecture** powered by LangGraph, ensuring deterministic execution and clear state transitions between agents.

```
┌─────────────────────────────────────────────────────────────┐
│                    ASR Workflow                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │  Initialize  │───▶│ Scan & Analyze│───▶│  Remediate │   │
│  └──────────────┘    └──────────────┘    └──────┬───────┘   │
│                                                   │         │
│                                                   ▼         │
│                     ┌─────────────────────────────────┐     │
│                     │   Decision: Continue or Done?   │     │
│                     └────┬───────────────────────┬────┘     │
│                          │                       │          │
│               ┌──────────▼──────────┐  ┌────────▼──────┐    │
│               │ Advance Threshold   │  │ Advance Phase │    │
│               └──────────┬──────────┘  └────────┬──────┘    │
│                          │                      │           │
│                          └──────────┬───────────┘           │
│                                     ▼                       │
│                          ┌────────────────────┐             │
│                          │ Generate Reports   │             │
│                          └────────┬───────────┘             │
│                                   ▼                         │
│                          ┌────────────────────┐             │
│                          │    Finalize        │             │
│                          └────────────────────┘             │
└─────────────────────────────────────────────────────────────┘
```

### Multi-Agent Collaboration

```
┌──────────────┐        ┌──────────────┐
│   Scanner    │───────▶│   Analyzer   │
│    Agent     │ Scan   │    Agent     │
│              │ Data   │              │
└──────────────┘        └──────┬───────┘
                               │ Prioritized
                               │ Vulnerabilities
                               ▼
                        ┌──────────────┐
                        │    Fixer     │
                        │    Agent     │
                        │              │
                        └──────┬───────┘
                               │ Fix Results
                               ▼
                        ┌──────────────┐
                        │   Reporter   │
                        │    Agent     │
                        └──────────────┘
```

---

## 📈 Project Results

### Vulnerability Reduction Performance

**Overall Achievement: 77.19% Reduction**

```
Initial Vulnerabilities:  57
├─ Dependencies: 50
├─ Secrets:       3
└─ Code Issues:   4

Final Vulnerabilities:    13
Total Fixed:              44
```

### Phase-by-Phase Breakdown

| Phase | Cycle | Threshold | Before | After | Fixed | Reduction |
|-------|-------|-----------|--------|-------|-------|-----------|
| **Phase 1: Dependencies** | 1 | Critical (≥7.0) | 50 | 32 | 18 | 36.0% |
| | 2 | High (≥5.0) | 32 | 25 | 7 | 21.9% |
| | 3 | Medium (≥3.0) | 25 | 12 | 13 | 52.0% |
| **Phase 2: Secrets** | 4 | Critical (≥7.0) | 15 | 13 | 2 | 13.3% |
| | 5 | High (≥5.0) | 13 | 13 | 0 | 0.0% |
| | 6 | Medium (≥3.0) | 13 | 13 | 0 | 0.0% |
| **Phase 3: Code** | 7 | Critical (≥7.0) | 17 | 17 | 0 | 0.0% |
| | 8 | High (≥5.0) | 17 | 13 | 4 | 23.5% |
| | 9 | Medium (≥3.0) | 13 | 13 | 0 | 0.0% |

### Integration Quality Metrics

**Overall Integration Score: 98.27%** (Ranked #1 among multi-agent systems)

| Metric | Score | Description |
|--------|-------|-------------|
| Communication Efficiency | 100.00% | Successful message passing between agents |
| Data Quality | 94.24% | Quality of data during agent handoffs |
| Dependency Coverage | 100.00% | Agent collaboration on decisions |
| Error Resilience | 100.00% | System's error handling capability |

**Statistics:**
- Total Agent Interactions: 52
- Successful Interactions: 52 (100%)
- Data Handoffs: 33
- Decision Dependencies: 21

---

## 🛠 Technology Stack

### Core Technologies
- **Python 3.8+** - Primary programming language
- **LangGraph 1.0.3** - State machine workflow orchestration
- **LangChain 1.0.5** - LLM integration framework

### Security Scanning Tools
- **Trivy** - Dependency & secret vulnerability scanning
- **Semgrep 1.52.0** - Code-level security analysis
- **Ollama** - Local LLM for code fixes (DeepSeek Coder)

### Data Processing & Visualization
- **Pandas 2.1.4** - Data manipulation
- **Matplotlib 3.8.2** - Visualization
- **Seaborn 0.13.0** - Statistical plotting
- **NumPy 1.26.2** - Numerical computing

### Additional Libraries
- **nvdlib 0.7.6** - NVD API integration
- **scikit-learn 1.3.2** - Machine learning utilities
- **python-dotenv 1.0.0** - Environment management

---

## 📂 Project Structure

```
ASR 1/
│
├── agents/                      # Multi-agent system components
│   ├── scanner/                 # Scanner Agent
│   │   └── scanner_agent.py    # Vulnerability detection (Trivy, Semgrep)
│   ├── analyzer/                # Analyzer Agent
│   │   └── analyzer_agent.py   # CVSS-based prioritization
│   ├── fixer/                   # Fixer Agent
│   │   └── fixer_agent.py      # Automated remediation with LLM
│   └── reporter/                # Reporter Agent
│       └── reporter_agent.py   # Reports & visualizations
│
├── graph/                       # LangGraph workflow definition
│   ├── state.py                # Global state management
│   ├── nodes.py                # Workflow nodes (agents)
│   ├── edges.py                # Conditional routing logic
│   └── workflow.py             # LangGraph orchestration
│
├── config/                      # Configuration files
│   └── config.py               # System settings & thresholds
│
├── utils/                       # Utility modules
│   ├── helpers.py              # Helper functions
│   ├── logger.py               # Logging utilities
│   ├── integration_metrics.py  # Agent integration tracking
│   └── integration_comparison.py # Multi-agent comparison
│
├── test_project/                # Target project for testing
│   ├── package.json            # Node.js dependencies
│   ├── routes/                 # Application routes
│   └── .env                    # Environment variables
│
├── reports/                     # Generated reports & visualizations
├── logs/                        # System logs
│
├── main_langgraph.py           # Main entry point (LangGraph)
├── semgrep_rules.yaml          # Custom Semgrep security rules
├── requirements.txt            # Python dependencies
└── README.md                   
```

---

## 🔧 Prerequisites

### Required Software

1. **Python 3.8 or higher**
   ```bash
   python --version
   ```

2. **Node.js & npm** (for test project)
   ```bash
   node --version  
   npm --version
   ```

3. **Trivy** (Security scanner)
   ```bash
   # Windows (using Chocolatey)
   choco install trivy

   # macOS (using Homebrew)
   brew install trivy

   # Linux
   wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
   echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
   sudo apt-get update
   sudo apt-get install trivy
   ```

4. **Semgrep** (Code analysis)
   ```bash
   pip install semgrep
   ```

5. **Ollama** (Local LLM)
   - Download from: https://ollama.ai/download
   - After installation, pull the DeepSeek Coder model:
   ```bash
   ollama pull deepseek-coder:latest
   ```

### System Requirements
- **RAM**: 8GB minimum (16GB recommended for LLM operations)
- **Disk Space**: 10GB minimum
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)

---

## 📥 Installation & Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/Deepak2518/ASR.git
cd ASR_2.0_Integration_Test
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt contents:**
```
requests==2.32.5
pandas==2.1.4
matplotlib==3.8.2
seaborn==0.13.0
python-dotenv==1.0.0
semgrep==1.52.0
langchain==1.0.5
langgraph==1.0.3
langchain-community==0.4.1
langchain-core==1.0.4
ollama==0.1.6
nvdlib==0.7.6
scikit-learn==1.3.2
numpy==1.26.2
```

### Step 4: Configure Test Project

Navigate to the test project and install its dependencies:

```bash
cd test_project
npm install
cd ..
```

### Step 5: Verify Ollama Setup

Ensure Ollama is running and the model is available:

```bash
# Start Ollama (if not running)
ollama serve

# In another terminal, verify the model
ollama list 
```

### Step 6: Configure Settings (Optional)

Edit `config/config.py` to customize:
- CVSS thresholds
- LLM model settings
- Report directories
- Scanning configurations

---

## 🚀 Usage

### Basic Usage

Run the complete ASR 2.0 workflow with a single command:

```bash
python main_langgraph.py
```

### What Happens During Execution

1. **Initialization** (2-3 seconds)
   - Sets up workflow state
   - Initializes all agents
   - Creates report directories

2. **Phase 1: Dependency Scanning** (30-60 seconds)
   - Scans package.json for vulnerabilities
   - Applies fixes in three threshold cycles
   - Re-scans after each fix cycle

3. **Phase 2: Secret Detection** (15-30 seconds)
   - Scans for exposed credentials
   - Masks detected secrets
   - Re-validates after fixes

4. **Phase 3: Code Analysis** (60-180 seconds)
   - Runs Semgrep security rules
   - Uses LLM to generate secure code fixes
   - Verifies fixes through re-scanning

5. **Report Generation** (10-15 seconds)
   - Creates vulnerability trend charts
   - Generates integration analysis
   - Compares with other multi-agent systems

### Expected Output

The system will display real-time progress:

```
============================================================
  ASR  - AGENTIC SECURITY REMEDIATOR
============================================================
🚀 Initialization complete
📅 Started at: 2025-11-15 07:07:39

============================================================
  AUTOMATED VULNERABILITY REMEDIATION
============================================================

============================================================
  PHASE 1: DEPENDENCY VULNERABILITIES
============================================================
🔍 Scanning dependencies...

📊 Total dependency vulnerabilities: 50

────────────────────────────────────────────────────────────
  Remediation Cycle 1
────────────────────────────────────────────────────────────

🎯 18 vulnerabilities selected (CVSS ≥ 7.0)
   📦 Dependencies: 18

============================================================
 FIXING DEPENDENCY VULNERABILITIES
============================================================
✅ Cycle complete: 50 → 32
   Fixed: 18 | Reduction: 36.0%

[... continues through all 9 cycles ...]

============================================================
  REMEDIATION COMPLETE
============================================================
⏱️  Duration: 241.19 seconds

📊 VULNERABILITY SUMMARY:
   Initial (Phase 1): 50 dependencies
   Added (Phase 2):   3 secrets
   Added (Phase 3):   4 code issues
   ─────────────────────────────────
   Total Initial:     57
   Final Remaining:   13
   Total Fixed:       44
   ✅ Overall Reduction: 77.19%

📁 Reports saved to: ./reports
```

---

## 🔄 How It Works

### Workflow Execution

ASR follows a **state machine architecture** with the following key components:

#### 1. **State Management** (`graph/state.py`)

The global state tracks:
```python
class ASRState(TypedDict):
    current_phase: str              # 'dependency', 'secret', 'code'
    current_cycle: int              # Current remediation cycle
    current_threshold: str          # 'small_scale', 'medium_scale', 'large_scale'
    current_vulnerabilities: List   # Active vulnerabilities
    initial_total: int              # Initial count
    scan_results: List              # All scan results
    metrics: Dict                   # Performance metrics
    total_fixed: int                # Total vulnerabilities fixed
    workflow_complete: bool         # Completion flag
```

#### 2. **Workflow Nodes** (`graph/nodes.py`)

Each node represents a stage in the workflow:

- **`initialize_workflow`**: Sets up initial state
- **`scan_and_analyze`**: Performs security scans and analysis
- **`remediate_vulnerabilities`**: Applies fixes based on threshold
- **`advance_threshold`**: Moves to next CVSS threshold
- **`advance_phase`**: Transitions to next scanning phase
- **`generate_reports`**: Creates visualizations and reports
- **`finalize_workflow`**: Completes execution and displays summary

#### 3. **Conditional Routing** (`graph/edges.py`)

Smart routing logic determines the next action:

```python
def should_continue_remediation(state: ASRState) -> str:
    # Check if all thresholds completed for current phase
    if more_thresholds_remain:
        return "advance_threshold"  # Continue with next threshold
    else:
        return "advance_phase"      # Move to next phase

def should_continue_phases(state: ASRState) -> str:
    if state['workflow_complete']:
        return "generate_reports"   # All phases done
    else:
        return "scan_and_analyze"   # Start new phase
```

### Remediation Strategy

#### Three-Phase Approach

1. **Phase 1: Dependencies**
   - Target: npm package vulnerabilities
   - Action: Update package.json versions
   - Tool: Trivy

2. **Phase 2: Secrets**
   - Target: Exposed credentials (API keys, tokens)
   - Action: Mask/redact secrets
   - Tool: Trivy

3. **Phase 3: Code**
   - Target: Code-level security issues
   - Action: LLM-generated secure code
   - Tool: Semgrep + Ollama (DeepSeek Coder)

#### Three-Threshold System

Each phase applies fixes in three cycles:

| Threshold | CVSS Score | Priority | Typical Issues |
|-----------|------------|----------|----------------|
| **Small Scale** | ≥ 7.0 | Critical | Remote code execution, SQL injection |
| **Medium Scale** | ≥ 5.0 | High | XSS, authentication bypass |
| **Large Scale** | ≥ 3.0 | Medium | Information disclosure, weak crypto |

---

##  Agent Details

### 1. Scanner Agent (`agents/scanner/scanner_agent.py`)

**Responsibilities:**
- Execute Trivy for dependency and secret scanning
- Run Semgrep for code analysis
- Parse and return scan results in JSON format

**Key Methods:**
```python
scanner.scan_dependencies()  # Trivy vulnerability scan
scanner.scan_secrets()        # Trivy secret detection
scanner.scan_code()           # Semgrep code analysis
```

**Integration Points:**
- Outputs to: Analyzer Agent (scan results)
- Triggered by: Workflow orchestration

---

### 2. Analyzer Agent (`agents/analyzer/analyzer_agent.py`)

**Responsibilities:**
- Extract vulnerabilities from scan results
- Calculate/estimate CVSS scores
- Rank vulnerabilities by severity
- Filter by CVSS threshold

**Key Methods:**
```python
analyzer.extract_dependency_vulnerabilities(scan_data)
analyzer.extract_secret_vulnerabilities(scan_data)
analyzer.extract_code_vulnerabilities(scan_data)
analyzer.rank_by_cvss(vulnerabilities)
analyzer.filter_by_threshold(vulnerabilities, threshold)
```

**CVSS Estimation Logic:**
```python
# For vulnerabilities without CVSS scores
SEVERITY_MAP = {
    'CRITICAL': 9.5,
    'HIGH': 7.5,
    'MEDIUM': 5.5,
    'LOW': 3.5
}
```

**Integration Points:**
- Inputs from: Scanner Agent (raw scan data)
- Outputs to: Fixer Agent (prioritized vulnerabilities)

---

### 3. Fixer Agent (`agents/fixer/fixer_agent.py`)

**Responsibilities:**
- Apply dependency version updates
- Mask/redact exposed secrets
- Generate secure code fixes using LLM
- Verify fixes through re-scanning

**Key Methods:**
```python
fixer.fix_dependency_vulnerabilities(vulns)  # Update package.json
fixer.fix_secret_vulnerabilities(vulns)      # Mask secrets
fixer.fix_code_vulnerabilities(vulns)        # LLM-based fixes
```

**LLM Integration:**
```python
# Uses Ollama with DeepSeek Coder
model: "deepseek-coder:latest"
temperature: 0.1  # Low for deterministic output
max_tokens: 2000
```

**Prompt Strategy:**
```
You are a code fixing assistant. Fix ONLY the listed security vulnerabilities.

File: vulnerable_code.js
Vulnerabilities:
- Line 45: SQL injection risk (CVSS: 9.8)
- Line 67: XSS vulnerability (CVSS: 7.5)

CRITICAL: Return ONLY valid code, no explanations.
```

**Integration Points:**
- Inputs from: Analyzer Agent (prioritized vulnerabilities)
- Outputs to: Scanner Agent (triggers re-scan)

---

### 4. Reporter Agent (`agents/reporter/reporter_agent.py`)

**Responsibilities:**
- Track metrics across all cycles
- Generate vulnerability trend charts
- Create integration quality reports
- Compare with other multi-agent systems

**Key Methods:**
```python
reporter.add_scan_result(phase, threshold, before, after)
reporter.generate_vulnerability_trend_chart()
reporter.generate_reduction_bar_chart()
reporter.generate_phase_comparison_chart()
reporter.generate_summary_report()
```

**Generated Reports:**
1. Vulnerability trend line chart
2. Reduction percentage bar chart
3. Phase comparison chart
4. Text summary report
5. Integration quality metrics
6. Multi-agent system comparison

**Integration Points:**
- Inputs from: All agents (aggregated data)
- Outputs to: File system (reports/ directory)

---

## 📊 Reports & Visualizations

ASR generates comprehensive reports in the `reports/` directory:

### 1. Vulnerability Trend Chart

![Vulnerability Trend](reports/vulnerability_trend_20251115_071118.png)

**Shows:**
- Before/after vulnerability counts
- Reduction at each cycle
- Overall trend across all 9 cycles

---

### 2. Reduction Percentage Chart

![Reduction Percentages](reports/reduction_percentages_20251115_071120.png)

**Shows:**
- Percentage reduction per cycle
- Effectiveness of each remediation phase
- Color-coded success metrics

---

### 3. Phase Comparison Chart

![Phase Comparison](reports/phase_comparison_20251115_071121.png)

**Shows:**
- Side-by-side before/after comparison
- Grouped by phase and threshold
- Quantitative impact visualization

---

### 4. Summary Report

**Text format report (`summary_report_*.txt`):**

```
======================================================================
ASR - AUTOMATED SECURITY REMEDIATION REPORT
======================================================================

OVERALL SUMMARY
======================================================================
Total Vulnerabilities (Initial):  57
Total Vulnerabilities (Final):    13
Total Fixed:                       44
Overall Reduction:                 77.19%

PHASE-BY-PHASE BREAKDOWN
======================================================================
[Detailed cycle-by-cycle results]
```

---

## 🔗 Multi-Agent Integration Analysis

### Agent Interaction Heatmap

![Agent Interactions](reports/agent_interaction_graph_20251115_071121.png)

**Shows:**
- Communication frequency between agents
- Scanner → Analyzer: 24 interactions
- Analyzer → Fixer: 9 interactions
- Fixer → Scanner: 16 interactions (re-scans)

---

### Data Flow Quality

![Data Flow Quality](reports/data_flow_quality_20251115_071122.png)

**Shows:**
- Data quality scores during handoffs
- Scanner → Analyzer: 95.8% quality
- Analyzer → Fixer: 90.0% quality

---

### Multi-Agent System Comparison

#### Radar Chart Comparison

![System Comparison](reports/multiagent_comparison_20251115_071122.png)

**Compares ASR 2.0 with:**
- CrewAI
- MetaGPT
- CAMEL
- AutoGPT

**Metrics:**
- Communication Efficiency
- Data Quality
- Dependency Coverage
- Error Resilience

---

#### Overall Integration Scores

![Overall Comparison](reports/overall_comparison_20251115_071123.png)

**Rankings:**
1. **ASR (Our System)**: 98.27% 
2. CrewAI: 85.75%
3. MetaGPT: 81.25%
4. CAMEL: 78.00%
5. AutoGPT: 67.50%

### Integration Quality Report

```
================================================================================
MULTI-AGENT INTEGRATION QUALITY REPORT
================================================================================

INTEGRATION QUALITY METRICS
================================================================================

1. Communication Efficiency:    100.00%
2. Data Quality Score:          94.24%
3. Dependency Coverage:         100.00%
4. Error Resilience:            100.00%

OVERALL INTEGRATION SCORE:      98.27%

Integration Rating: EXCELLENT - Highly integrated system

DETAILED STATISTICS
================================================================================
Total Agent Interactions:       52
Successful Interactions:        52
Data Handoffs:                  33
Decision Dependencies:          21
```

---

## ⚙️ Configuration

### CVSS Thresholds (`config/config.py`)

Customize remediation priorities:

```python
THRESHOLDS = {
    "small_scale": 0.7,   # CVSS >= 7.0 (Critical)
    "medium_scale": 0.5,  # CVSS >= 5.0 (High)
    "large_scale": 0.3    # CVSS >= 3.0 (Medium)
}
```

### LLM Configuration

Adjust AI code fixing behavior:

```python
LLM_CONFIG = {
    "model": "deepseek-coder:latest",
    "base_url": "http://localhost:11434",
    "temperature": 0.1,     # Lower = more deterministic
    "max_tokens": 2000      # Maximum response length
}
```

### Scanning Configuration

Enable/disable specific scan types:

```python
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
```

### Custom Semgrep Rules

Edit `semgrep_rules.yaml` to add custom security rules:

```yaml
rules:
  - id: custom-sql-injection
    pattern: db.query($QUERY + ...)
    message: Potential SQL injection
    severity: ERROR
    languages: [javascript]
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Trivy Not Found

**Error:**
```
'trivy' is not recognized as an internal or external command
```

**Solution:**
```bash
# Install Trivy
# Windows (PowerShell as Admin)
choco install trivy

# Verify installation
trivy --version
```

---

#### 2. Ollama Connection Error

**Error:**
```
ConnectionError: Cannot connect to Ollama server
```

**Solution:**
```bash
# Start Ollama service
ollama serve

# In another terminal, verify
curl http://localhost:11434/api/tags
```

---

#### 3. LLM Model Not Found

**Error:**
```
Model 'deepseek-coder:latest' not found
```

**Solution:**
```bash
# Pull the model
ollama pull deepseek-coder:latest

# Verify
ollama list
```

---

#### 4. Package Lock Update Fails

**Error:**
```
npm install --package-lock-only failed
```

**Solution:**
```bash
cd test_project
rm package-lock.json
npm install
cd ..
```

---

#### 5. Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'langgraph'
```

**Solution:**
```bash
# Ensure virtual environment is activated
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

#### 6. Memory Issues with LLM

**Error:**
```
Out of memory during LLM code generation
```

**Solution:**
- Reduce `max_tokens` in `config/config.py`
- Use a smaller model: `ollama pull deepseek-coder:1.3b`
- Close other applications to free RAM

---

#### 7. Semgrep Scan Timeout

**Error:**
```
Semgrep scan timed out
```

**Solution:**
- Increase timeout in `agents/scanner/scanner_agent.py`:
```python
result = subprocess.run(cmd, timeout=600)
```

---

## 🎯 Key Differentiators

### Why ASR Outperforms Other Systems

1. **LangGraph State Machine Architecture**
   - Deterministic workflow execution
   - Clear state transitions
   - Built-in error handling and recovery
   - Visual workflow debugging

2. **Domain-Specific Agent Design**
   - Each agent specialized for its task
   - Optimized communication protocols
   - Minimal information loss between agents

3. **Continuous Re-scanning Loop**
   - Verifies fixes immediately after application
   - Adaptive workflow based on results
   - Ensures fix quality through validation

4. **Comprehensive Integration Tracking**
   - Real-time monitoring of agent interactions
   - Data quality metrics at each handoff
   - Decision dependency mapping

5. **Multi-Threshold Remediation**
   - Prioritizes critical issues first
   - Gradual reduction of attack surface
   - Balances thoroughness with efficiency

---

## 🔮 Future Enhancements

### Planned Features

1. **Multi-Language Support**
   - Python project scanning
   - Java/Spring Boot analysis
   - Go module vulnerability detection

2. **Cloud Integration**
   - GitHub Actions integration
   - GitLab CI/CD pipeline support
   - AWS/Azure security scanning

3. **Advanced LLM Capabilities**
   - Multi-model support (Claude, GPT-4)
   - Ensemble voting for code fixes
   - Fine-tuned security-specific models

4. **Real-time Monitoring**
   - WebSocket-based live updates
   - Dashboard UI for visualization
   - Slack/email notifications

5. **Machine Learning Enhancements**
   - Vulnerability prediction models
   - False positive reduction
   - Custom CVSS scoring based on project context

6. **Extended Scanning**
   - Container image scanning
   - Infrastructure-as-Code (IaC) analysis
   - Supply chain security checks

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Ways to Contribute

1. **Report Bugs**
   - Open an issue with detailed reproduction steps
   - Include system information and logs

2. **Suggest Features**
   - Propose new capabilities or improvements
   - Discuss implementation approaches

3. **Submit Pull Requests**
   - Fork the repository
   - Create a feature branch
   - Submit PR with clear description

4. **Improve Documentation**
   - Fix typos or unclear sections
   - Add examples or tutorials
   - Translate documentation

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/Deepak2518/ASR.git
cd ASR_2.0_Integration_Test

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and test
python main_langgraph.py

# Commit and push
git add .
git commit -m "Add: your feature description"
git push origin feature/your-feature-name

# Open pull request on GitHub
```

### Code Style

- Follow PEP 8 for Python code
- Add docstrings to all functions
- Include type hints where applicable
- Write unit tests for new features

---

## 🙏 Acknowledgments

### Technologies & Tools
- **LangGraph** - For the state machine orchestration framework
- **Anthropic** - For LangChain and multi-agent patterns
- **Aqua Security** - For Trivy vulnerability scanner
- **Semgrep** - For static code analysis
- **Ollama** - For local LLM hosting

### Inspiration
- Multi-agent system research from Stanford, MIT, and OpenAI
- Security best practices from OWASP and NIST
- DevSecOps principles from the CNCF community

---

## 📞 Contact & Support

### Getting Help

- **Issues**: [GitHub Issues](https://github.com/Deepak2518/ASR/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Deepak2518/ASR/discussions)
- **Email**: kolledeepak25@gmail.com

### Project Status

- **Version**: 2.0.0
- **Status**: Active Development
- **Last Updated**: November 2025

---

## 📊 Project Metrics

### Performance Benchmarks

- **Average Execution Time**: 3-5 minutes
- **Dependency Scan**: ~5 seconds
- **Secret Scan**: ~3 seconds
- **Code Scan**: ~8 seconds
- **LLM Code Fix**: ~15 seconds per file

### Test Environment

- **Test Project**: Node.js Express application
- **Initial Vulnerabilities**: 57
- **Vulnerability Types**: Dependencies (50), Secrets (3), Code (4)
- **Final Vulnerabilities**: 13
- **Success Rate**: 77.19% reduction

---

## 🌟 Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with ❤️ using LangGraph, Python, and AI**

*Last Updated: November 15, 2025*
