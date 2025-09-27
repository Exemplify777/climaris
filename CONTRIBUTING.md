# Contributing to Climaris

Thank you for your interest in contributing to Climaris! This document provides guidelines and information for contributors.

## 🤝 **How to Contribute**

### **Reporting Issues**

Before creating an issue, please:
1. Check if the issue already exists
2. Use the appropriate issue template
3. Provide detailed information about the problem

**Issue Types:**
- 🐛 **Bug Report**: Something isn't working as expected
- ✨ **Feature Request**: Suggest a new feature or enhancement
- 📚 **Documentation**: Help improve documentation
- ❓ **Question**: Ask a question about the project

### **Making Changes**

1. **Fork the repository**
   ```bash
   git clone https://github.com/Exemplify777/climaris.git
   cd climaris
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Set up development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements/dev.txt
   ```

4. **Make your changes**
   - Follow the coding standards
   - Add tests for new functionality
   - Update documentation as needed

5. **Run tests**
   ```bash
   python -m pytest tests/ -v
   ```

6. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add amazing feature"
   ```

7. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```

8. **Create a Pull Request**
   - Use the PR template
   - Provide a clear description
   - Link related issues

## 📋 **Development Guidelines**

### **Code Standards**

- **Python**: Follow PEP 8 style guidelines
- **Documentation**: Use docstrings for all functions and classes
- **Type Hints**: Use type hints for better code clarity
- **Testing**: Write tests for all new functionality

### **Project Structure**

```
climaris/
├── src/                    # Source code
│   ├── api/               # API endpoints
│   ├── analytics/         # Analytics modules
│   ├── data/              # Data management
│   ├── ml/                # Machine learning
│   ├── security/          # Security features
│   └── tenant/            # Multi-tenant support
├── tests/                 # Test suite
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── e2e/              # End-to-end tests
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── config/                # Configuration files
```

### **Testing Requirements**

- **Unit Tests**: All new code must have unit tests
- **Integration Tests**: Test component interactions
- **Coverage**: Maintain test coverage above 90%
- **Performance**: Consider performance implications

### **Documentation**

- **Code Comments**: Explain complex logic
- **Docstrings**: Document all public functions and classes
- **README Updates**: Update relevant documentation
- **API Documentation**: Document new API endpoints

## 🧪 **Testing**

### **Running Tests**

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/unit/ -v
python -m pytest tests/integration/ -v
python -m pytest tests/e2e/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run specific test file
python -m pytest tests/unit/test_database.py -v
```

### **Test Categories**

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Performance Tests**: Test system performance

## 🔧 **Development Setup**

### **Prerequisites**

- Python 3.13+
- PostgreSQL 13+ with PostGIS
- Redis 6.0+
- Docker (optional)

### **Local Development**

1. **Clone and setup**
   ```bash
   git clone https://github.com/Exemplify777/climaris.git
   cd climaris
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements/dev.txt
   ```

2. **Configure environment**
   ```bash
   cp config/environment.example .env
   # Edit .env with your configuration
   ```

3. **Initialize database**
   ```bash
   python scripts/setup_database.py
   ```

4. **Run the platform**
   ```bash
   python scripts/start_climaris_simple.py
   ```

### **Docker Development**

```bash
# Start development stack
docker-compose -f docker-compose.dev.yml up -d

# Access services
# Airflow: http://localhost:8080
# GeoServer: http://localhost:8081
# MLflow: http://localhost:5000
```

## 📝 **Pull Request Process**

### **Before Submitting**

1. **Run tests**: Ensure all tests pass
2. **Check coverage**: Maintain test coverage
3. **Update docs**: Update relevant documentation
4. **Follow standards**: Follow coding standards

### **PR Template**

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

### **Review Process**

1. **Automated Checks**: CI/CD pipeline runs tests
2. **Code Review**: Maintainers review the code
3. **Feedback**: Address any feedback
4. **Merge**: Once approved, changes are merged

## 🏷️ **Release Process**

### **Versioning**

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### **Release Notes**

- Document all changes
- Highlight breaking changes
- Include migration guides if needed

## 🤔 **Getting Help**

### **Questions**

- **GitHub Discussions**: Ask questions in discussions
- **Issues**: Use issues for bug reports and feature requests
- **Documentation**: Check the docs/ directory

### **Community**

- **Code of Conduct**: Be respectful and inclusive
- **Help Others**: Help fellow contributors
- **Share Knowledge**: Share your expertise

## 📚 **Resources**

- **Documentation**: [docs/](docs/)
- **API Reference**: [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- **Architecture**: [docs/architecture/README.md](docs/architecture/README.md)
- **ML Guide**: [docs/ml/README.md](docs/ml/README.md)

## 🙏 **Thank You**

Thank you for contributing to Climaris! Your contributions help make climate risk analysis more accessible to everyone.

---

**Happy coding! 🌍🌡️📊**