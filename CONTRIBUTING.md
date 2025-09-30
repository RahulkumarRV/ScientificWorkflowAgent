# Contributing to Geo Agent

Thank you for your interest in contributing to the Geo Agent project! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Code Standards](#code-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Types of Contributions](#types-of-contributions)

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Git
- Basic understanding of geospatial concepts
- Familiarity with scientific workflows

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/geo_agent.git
   cd geo_agent
   ```

3. Add the upstream remote:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/geo_agent.git
   ```

## 🛠️ Development Setup

1. **Set up the development environment**:
   ```bash
   ./setup.sh
   ```

2. **Install development dependencies**:
   ```bash
   source venv/bin/activate
   pip install -r requirements-dev.txt
   ```

3. **Set up pre-commit hooks** (optional but recommended):
   ```bash
   pre-commit install
   ```

4. **Validate your setup**:
   ```bash
   python validate_setup.py
   ```

## 📝 Contributing Guidelines

### Before You Start

1. **Check existing issues** - Look for related issues or feature requests
2. **Create an issue** - If none exists, create one to discuss your idea
3. **Get feedback** - Wait for maintainer feedback before starting work
4. **Start small** - Begin with small, focused contributions

### Workflow

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/issue-number
   ```

2. **Make your changes**:
   - Write code following our standards
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**:
   ```bash
   python -m pytest tests/
   python basic_demo.py
   python validate_setup.py
   ```

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add new spatial analysis tool"
   ```

5. **Push and create PR**:
   ```bash
   git push origin feature/your-feature-name
   ```

## 🎯 Code Standards

### Python Style

We follow PEP 8 with some modifications:

- **Line length**: 88 characters (Black formatter)
- **Import order**: Use `isort` for import sorting
- **Type hints**: Use type hints for all public functions
- **Docstrings**: Use Google-style docstrings

### Code Quality Tools

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### Example Code Style

```python
from typing import List, Optional, Dict, Any
import geopandas as gpd
from shapely.geometry import Point

def analyze_spatial_data(
    data: gpd.GeoDataFrame,
    buffer_distance: float = 1000.0,
    filters: Optional[Dict[str, Any]] = None
) -> gpd.GeoDataFrame:
    """Analyze spatial data with buffering and filtering.
    
    Args:
        data: Input geodataframe with spatial geometries
        buffer_distance: Buffer distance in meters
        filters: Optional filters to apply to data
        
    Returns:
        Processed geodataframe with analysis results
        
    Raises:
        ValueError: If data is empty or invalid
    """
    if data.empty:
        raise ValueError("Input data cannot be empty")
    
    # Apply filters if provided
    if filters:
        for column, value in filters.items():
            data = data[data[column] == value]
    
    # Apply buffer
    buffered_data = data.copy()
    buffered_data['geometry'] = data.geometry.buffer(buffer_distance)
    
    return buffered_data
```

## 🧪 Testing

### Writing Tests

- Place tests in the `tests/` directory
- Mirror the source structure in test structure
- Use descriptive test names
- Include both unit and integration tests

### Test Categories

1. **Unit Tests**: Test individual functions/classes
2. **Integration Tests**: Test component interactions
3. **System Tests**: Test end-to-end workflows
4. **Performance Tests**: Test with large datasets

### Example Test

```python
import pytest
import geopandas as gpd
from shapely.geometry import Point
from src.tools.spatial import SpatialAnalysis

class TestSpatialAnalysis:
    """Test spatial analysis functionality."""
    
    @pytest.fixture
    def sample_geodataframe(self):
        """Create sample geodataframe for testing."""
        data = {
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C'],
            'geometry': [
                Point(0, 0),
                Point(1, 1), 
                Point(2, 2)
            ]
        }
        return gpd.GeoDataFrame(data, crs='EPSG:4326')
    
    def test_buffer_analysis(self, sample_geodataframe):
        """Test buffer analysis functionality."""
        analyzer = SpatialAnalysis()
        result = analyzer.buffer_analysis(
            sample_geodataframe, 
            buffer_distance=1000
        )
        
        assert len(result) == len(sample_geodataframe)
        assert 'buffer_area' in result.columns
        assert all(result['buffer_area'] > 0)
```

## 📚 Documentation

### Documentation Requirements

- **Docstrings**: All public functions and classes
- **README updates**: For new features or major changes
- **API documentation**: Auto-generated from docstrings
- **Examples**: Working code examples for new features

### Documentation Style

Use Google-style docstrings:

```python
def process_workflow(
    workflow_config: Dict[str, Any],
    data_sources: List[str]
) -> WorkflowResult:
    """Process a scientific workflow with given configuration.
    
    This function orchestrates the execution of a scientific workflow
    by coordinating data sources, tools, and analysis steps.
    
    Args:
        workflow_config: Configuration dictionary containing:
            - steps: List of workflow steps
            - parameters: Execution parameters
            - output_format: Desired output format
        data_sources: List of data source identifiers
        
    Returns:
        WorkflowResult containing:
            - results: Analysis results
            - metadata: Execution metadata
            - visualizations: Generated plots/maps
            
    Raises:
        WorkflowError: If workflow execution fails
        ValidationError: If configuration is invalid
        
    Example:
        >>> config = {
        ...     'steps': ['fetch_data', 'analyze', 'visualize'],
        ...     'parameters': {'region': 'Karnataka'}
        ... }
        >>> result = process_workflow(config, ['microwatershed_api'])
        >>> print(result.summary)
    """
```

## 🔄 Pull Request Process

### PR Checklist

Before submitting a PR, ensure:

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] New features have tests
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated (if applicable)
- [ ] PR description explains the changes

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Tests added/updated
- [ ] Documentation updated
```

### Review Process

1. **Automated checks** run (tests, linting, etc.)
2. **Code review** by maintainers
3. **Feedback incorporation** 
4. **Final approval** and merge

## 🎯 Types of Contributions

### 🛠️ New Tools and Algorithms

Adding new analytical tools or algorithms:

1. Create tool class in `src/tools/`
2. Register in tool registry
3. Add to knowledge graph
4. Include comprehensive tests
5. Provide usage examples

### 🌐 API Integrations

Adding new external API integrations:

1. Create API wrapper in `src/apis/`
2. Handle authentication and rate limiting
3. Add error handling and retries
4. Include API documentation
5. Provide integration examples

### 📊 Visualization Features

Adding new visualization capabilities:

1. Extend `src/tools/visualization.py`
2. Support multiple output formats
3. Include interactive features
4. Ensure accessibility
5. Add visualization examples

### 🐛 Bug Fixes

Fixing existing issues:

1. Reference issue number in commit
2. Include regression tests
3. Update documentation if needed
4. Verify fix doesn't break existing functionality

### 📚 Documentation

Improving documentation:

1. Update relevant markdown files
2. Add code examples
3. Include screenshots/diagrams
4. Review for clarity and accuracy

### 🧪 Testing

Improving test coverage:

1. Identify untested areas
2. Add unit and integration tests
3. Include edge case testing
4. Performance testing for large datasets

## 🏷️ Commit Message Convention

We use conventional commits for clear history:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Maintenance tasks

### Examples

```bash
feat(spatial): add buffer analysis tool
fix(database): resolve PostGIS connection issue
docs(readme): update installation instructions
test(workflows): add integration tests for workflow builder
```

## 🆘 Getting Help

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Code Reviews**: Feedback on pull requests

### Reporting Issues

When reporting issues, include:

1. **Environment details** (OS, Python version, etc.)
2. **Steps to reproduce** the issue
3. **Expected vs actual behavior**
4. **Error messages** and stack traces
5. **Minimal code example** if applicable

### Feature Requests

When requesting features:

1. **Describe the use case** and motivation
2. **Provide examples** of how it would be used
3. **Consider implementation** approaches
4. **Discuss alternatives** you've considered

## 🙏 Recognition

Contributors will be recognized in:

- **CONTRIBUTORS.md** file
- **Release notes** for significant contributions
- **Documentation** for major features

## 📄 License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for contributing to Geo Agent! Your efforts help make scientific workflows more accessible and powerful. 🚀