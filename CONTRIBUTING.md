# Contributing to SOC Automation Platform

Thank you for considering contributing to the SOC Automation Platform! This document provides guidelines for contributions.

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce**
- **Expected behavior**
- **Actual behavior**
- **Environment details** (OS, Python version, etc.)
- **Log output** (if applicable)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case explanation**
- **Proposed solution**
- **Alternative solutions considered**

### Pull Requests

1. **Fork the repository**
2. **Create a branch** from `main`
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes**
   - Follow the code style guidelines
   - Add tests for new functionality
   - Update documentation as needed

4. **Commit your changes**
   ```bash
   git commit -m 'Add amazing feature'
   ```

5. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```

6. **Open a Pull Request**

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/SOC-Automation.git
cd SOC-Automation

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # if available

# Run tests
pytest

# Run linter
flake8 app/
black app/ --check
```

## Code Style

- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for functions and classes
- Keep functions focused and small
- Use meaningful variable names

### Example

```python
from typing import List, Dict, Optional

def process_alerts(
    alerts: List[Dict],
    severity_filter: Optional[str] = None
) -> List[Dict]:
    """
    Process and filter alerts based on severity.
    
    Args:
        alerts: List of alert dictionaries
        severity_filter: Optional severity level to filter by
    
    Returns:
        Filtered list of alerts
    """
    if severity_filter:
        return [a for a in alerts if a.get("severity") == severity_filter]
    return alerts
```

## Testing

- Write unit tests for new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

## Documentation

- Update README.md for user-facing changes
- Update API.md for API changes
- Add docstrings to new functions/classes
- Update DEPLOYMENT.md for deployment changes

## Commit Messages

Use clear and meaningful commit messages:

- `feat: Add new threat intelligence source`
- `fix: Correct correlation engine bug`
- `docs: Update API documentation`
- `test: Add tests for playbook engine`
- `refactor: Improve alert processing logic`

## Project Structure

```
SOC-Automation/
├── app/
│   ├── integrations/    # External service integrations
│   ├── services/        # Business logic
│   ├── ml/             # Machine learning models
│   └── main.py         # FastAPI application
├── playbooks/          # SOAR playbooks
├── scripts/            # Utility scripts
├── tests/              # Test files
└── docs/               # Documentation
```

## Areas for Contribution

### High Priority
- Additional threat intelligence sources
- More SOAR playbook templates
- Enhanced ML models
- Performance optimizations
- Security improvements

### Medium Priority
- Additional integrations (EDR, SIEM, etc.)
- UI/Dashboard development
- Advanced correlation rules
- Webhook support
- Export/import functionality

### Good First Issues
- Documentation improvements
- Test coverage improvements
- Code cleanup and refactoring
- Example use cases
- Docker optimization

## Getting Help

- Open an issue for questions
- Join discussions in GitHub Discussions
- Check existing documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
