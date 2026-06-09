# PII Shield - Contributing Guidelines

Thank you for your interest in contributing to PII Shield!

## Code of Conduct

Be respectful, inclusive, and professional in all interactions.

## How to Contribute

### Reporting Bugs
1. Check if issue already exists
2. Provide detailed description
3. Include steps to reproduce
4. Share system information

### Suggesting Features
1. Check existing feature requests
2. Provide clear description and use case
3. Explain expected behavior
4. Provide examples if possible

### Submitting Code

1. Fork the repository
2. Create feature branch: `git checkout -b feature/name`
3. Follow code style guidelines
4. Add tests for new functionality
5. Update documentation
6. Commit with clear messages
7. Push and create Pull Request

## Development Setup

```bash
# Clone repo
git clone https://github.com/yourusername/PII-Shield.git
cd PII-Shield

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install pytest

# Run tests
pytest

# Run backend
python main.py
```

## Code Style

- Follow PEP 8 for Python
- Use type hints
- Write docstrings
- Include comments for complex logic
- Use meaningful variable names

## Testing

- Write tests for new features
- Ensure all tests pass
- Aim for >80% coverage

## Documentation

- Update README.md if needed
- Add docstrings to functions
- Update API docs for new endpoints
- Include examples

## License

By contributing, you agree your code will be licensed under MIT License.

---

Happy contributing! 🚀
