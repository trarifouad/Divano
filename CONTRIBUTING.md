# Contributing to Divano

Thank you for your interest in contributing to Divano! This document provides guidelines for contributing to the project.

## Getting Started

### Initial Setup

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/Divano.git
   cd Divano
   ```
3. Run the setup script to configure your development environment:
   
   **On Linux/Mac:**
   ```bash
   ./setup_dev.sh
   ```
   
   **On Windows:**
   ```bash
   setup_dev.bat
   ```
   
   This script will:
   - Configure git to handle divergent branches (`git config pull.rebase false`)
   - Create a virtual environment
   - Install dependencies
   - Copy `.env.example` to `.env` if needed

### Manual Git Configuration

If you prefer to set up manually, configure git to handle divergent branches:

```bash
git config pull.rebase false
```

This prevents the "divergent branches" error when pulling changes.

## Git Workflow

### Working on a Feature or Bug Fix

1. Create a new branch from `main`:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and commit them:
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

3. Push your branch to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

4. Create a Pull Request from your fork to the main repository

### Keeping Your Branch Up to Date

To sync your branch with the main repository:

```bash
git checkout main
git pull origin main
git checkout feature/your-feature-name
git merge main
```

Resolve any conflicts if they occur.

## Code Style

- Follow PEP 8 guidelines for Python code
- Use meaningful variable and function names
- Add docstrings to classes and functions
- Keep functions focused on a single responsibility

## Testing

Before submitting a pull request:

1. Run existing tests:
   ```bash
   pytest tests/
   ```

2. Add tests for new functionality
3. Ensure all tests pass

## Pull Request Guidelines

- Provide a clear description of the changes
- Reference any related issues
- Ensure your code follows the project's style guidelines
- Make sure all tests pass
- Keep pull requests focused on a single feature or bug fix

## Questions?

If you have any questions, feel free to open an issue for discussion.

## License

By contributing to Divano, you agree that your contributions will be licensed under the same license as the project.
