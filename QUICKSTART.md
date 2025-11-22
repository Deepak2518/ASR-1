# ASR - Quick Start Guide

Get ASR running in 5 minutes! ⚡

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Node.js & npm installed
- [ ] 8GB+ RAM available
- [ ] 10GB+ disk space

## Installation Steps

### 1. Install External Tools (5 minutes)

```bash
# Windows (PowerShell as Admin)
choco install trivy
pip install semgrep

# Download and install Ollama from https://ollama.ai/download
# After installation:
ollama pull deepseek-coder:latest

# macOS
brew install trivy
pip install semgrep
# Install Ollama from website, then pull model

# Linux (Ubuntu/Debian)
# Trivy
wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
sudo apt-get update && sudo apt-get install trivy

# Semgrep
pip install semgrep

# Ollama
curl https://ollama.ai/install.sh | sh
ollama pull deepseek-coder:latest
```

### 2. Setup Project (2 minutes)

```bash
# Clone repository
git clone https://github.com/Deepak2518/ASR.git
cd ASR_2.0_Integration_Test

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Setup test project
cd test_project
npm install
cd ..
```

### 3. Run ASR (3 minutes)

```bash
# Ensure Ollama is running
# Open a separate terminal and run:
ollama serve

# Run ASR
python main_langgraph.py
```

## Expected Output

You should see:

```
============================================================
  ASR - AGENTIC SECURITY REMEDIATOR
============================================================
🚀 Initialization complete
📅 Started at: 2025-XX-XX XX:XX:XX

============================================================
  AUTOMATED VULNERABILITY REMEDIATION
============================================================

... [scanning and fixing] ...

============================================================
  REMEDIATION COMPLETE
============================================================
⏱️  Duration: ~240 seconds

📊 VULNERABILITY SUMMARY:
   Total Initial:     XX
   Final Remaining:   XX
   Total Fixed:       XX
   ✅ Overall Reduction: XX%

📁 Reports saved to: ./reports
```

## Verify Success

Check the `reports/` directory for:

- ✅ Vulnerability trend charts (PNG)
- ✅ Summary report (TXT)
- ✅ Integration quality report (TXT)
- ✅ Multi-agent comparison charts (PNG)

## Troubleshooting

### Trivy not found
```bash
# Verify installation
trivy --version

# If not found, reinstall
# See installation step 1 above
```

### Ollama connection error
```bash
# Start Ollama server
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

### LLM model missing
```bash
# Pull the model
ollama pull deepseek-coder:latest

# Verify
ollama list
```

### npm install fails
```bash
cd test_project
rm -rf node_modules package-lock.json
npm install
cd ..
```

## Next Steps

1. **Customize Configuration**: Edit `config/config.py` to adjust thresholds
2. **Add Custom Rules**: Modify `semgrep_rules.yaml` for project-specific security rules
3. **Review Reports**: Check `reports/` directory for detailed analysis
4. **Read Full Docs**: See [README.md](README.md) for complete documentation

## Common Commands

```bash
# Run ASR
python main_langgraph.py

# View logs
tail -f logs/asr_*.log

# Clear reports
rm -rf reports/*

# Reset test project
cd test_project
git checkout package.json package-lock.json
cd ..
```

## Performance Tips

- **Faster Execution**: Disable code scanning in `config/config.py` if not needed
- **Less Memory**: Use smaller LLM model: `ollama pull deepseek-coder:1.3b`
- **Detailed Logs**: Set `LOG_CONFIG['level'] = 'DEBUG'` in `config/config.py`

## Getting Help

- 📖 Full documentation: [README.md](README.md)
- 🐛 Report issues: [GitHub Issues](https://github.com/Deepak2518/ASR/issues)
- 💬 Ask questions: [GitHub Discussions](https://github.com/Deepak2518/ASR/discussions)

---

**That's it! You're ready to use ASR 2.0! 🎉**

*For detailed architecture, agent design, and advanced configuration, see the [full README](README.md).*
