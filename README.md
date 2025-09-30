# Geo Agent - Scientific Workflow Agent System

An intelligent agentic system that automatically builds scientific workflows by combining geospatial data from the CoRE stack with external APIs and algorithms to produce novel scientific insights.

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (Python 3.9+ recommended)
- **PostgreSQL 14+** with **PostGIS 3.0+** (recommended for spatial operations)
- **Git** for cloning the repository

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd geo_agent
   ```

2. **Run the automated setup**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
   This will:
   - Create a Python virtual environment
   - Install all dependencies
   - Create necessary directories
   - Set up configuration files
   - Optionally configure PostgreSQL with PostGIS

3. **Manual setup** (if you prefer):
   ```bash
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install --upgrade pip
   pip install -r requirements.txt
   
   # Create directories
   mkdir -p data logs cache
   
   # Copy environment config
   cp .env.example .env
   ```

### Configuration

1. **Edit the `.env` file** with your API keys and settings:
   ```bash
   # Required API Keys
   OPENAI_API_KEY=your_openai_api_key_here
   CORE_STACK_API_KEY=your_core_stack_api_key_here
   GOOGLE_PLACES_API_KEY=your_google_places_api_key_here
   
   # Database (PostgreSQL recommended)
   DATABASE_URL=postgresql://username:password@localhost:5432/geo_agent_db
   ```

2. **Set up PostgreSQL with PostGIS** (recommended):
   ```bash
   ./setup_postgresql.sh
   ```

### Running Examples

1. **Activate the environment** (if not already active):
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Run basic functionality test**:
   ```bash
   python basic_demo.py
   ```

3. **Run full demo with APIs**:
   ```bash
   python full_demo.py
   ```

4. **PostgreSQL spatial examples**:
   ```bash
   python examples/postgresql_demo.py
   ```

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Usage Examples](#usage-examples)
- [API Reference](#api-reference)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

This system implements a knowledge graph-driven scientific agent inspired by the SciToolAgent architecture. It combines:

- **LLM-powered reasoning** for intelligent workflow planning
- **Geospatial data integration** from the CoRE stack
- **External API orchestration** (Google Places, weather, etc.)
- **Automated workflow generation** using STACD DAGs
- **PostgreSQL + PostGIS** for advanced spatial operations

### Use Cases

1. **🌾 Agricultural Intelligence**
   - Fertilizer accessibility analysis by intersecting micro-watersheds with shop locations
   - Crop risk assessment combining drought data with market access
   - Soil health monitoring with satellite data integration

2. **🌲 Environmental Conservation**
   - Forest restoration planning with native species databases
   - Biodiversity hotspot identification using habitat quality metrics
   - Water resource management with precipitation and usage data

3. **🏙️ Urban Planning**
   - Land use optimization with demographic and geographic data
   - Infrastructure impact assessment using spatial modeling
   - Climate adaptation planning with risk analysis

---

## ✨ Features

### Core Agent System
- 🧠 **LLM-powered reasoning** with OpenAI GPT-4 or Anthropic Claude
- 🔍 **Intelligent tool discovery** and selection
- 🔄 **Workflow orchestration** with dependency management
- 🛡️ **Safety checks** and validation
- 📊 **Result tracking** and audit trails

### Data Integration
- 🌍 **CoRE stack APIs** (micro-watersheds, rainfall, land-use)
- 🗺️ **External APIs** (Google Places, weather services)
- 📍 **Geospatial processing** with GeoPandas and Shapely
- ⚡ **Real-time data** fetching and intelligent caching
- 🔄 **Data transformation** pipelines

### Database & Persistence  
- 🐘 **PostgreSQL with PostGIS** for advanced spatial operations
- 📈 **Spatial analysis** with native PostGIS functions
- 📋 **Workflow tracking** with complete audit trails
- 🔗 **Data lineage** tracking sources and transformations
- ⚡ **Performance optimization** for large-scale scientific workloads
- 👥 **Concurrent access** for multi-agent collaboration

### Workflow Generation
- 📊 **STACD DAG** creation and modification
- 🔧 **Dynamic pipeline** construction
- 🔄 **Algorithm substitution** and optimization
- ✅ **Result validation** and quality checks
- 📈 **Performance monitoring** and metrics

---

## 🏗️ Architecture

```
geo_agent/
├── src/
│   ├── core/              # Core agent system
│   │   ├── agent.py       # Main agent class
│   │   └── config.py      # Configuration management
│   ├── tools/             # Tool registry and implementations
│   │   ├── registry.py    # Tool discovery and management
│   │   ├── spatial.py     # Geospatial tools
│   │   ├── analysis.py    # Analysis algorithms
│   │   └── visualization.py # Data visualization
│   ├── apis/              # API integrations
│   │   ├── core_stack.py  # CoRE stack integration
│   │   └── external.py    # External API wrappers
│   ├── workflows/         # Workflow orchestration
│   │   ├── builder.py     # Workflow construction
│   │   └── executor.py    # Workflow execution
│   ├── knowledge/         # Knowledge graph and tool discovery
│   │   └── graph.py       # Knowledge graph implementation
│   ├── database/          # Database operations
│   │   └── manager.py     # Database connection and queries
│   ├── safety/            # Safety and validation
│   │   └── validator.py   # Input/output validation
│   └── utils/             # Utilities
│       ├── logging.py     # Logging configuration
│       └── caching.py     # Caching mechanisms
├── examples/              # Usage examples and demos
├── data/                  # Data files and cache
├── logs/                  # Application logs
└── tests/                 # Test files
```

---

## 💡 Usage Examples

### Basic Usage

```python
from src.core.agent import ScientificWorkflowAgent

# Initialize the agent
agent = ScientificWorkflowAgent()

# Analyze agricultural accessibility
result = agent.analyze(
    "Find micro-watersheds with poor fertilizer accessibility and suggest intervention strategies"
)

print(result.summary)
print(result.recommendations)
```

### Advanced Workflow

```python
from src.core.agent import ScientificWorkflowAgent
from src.workflows.builder import WorkflowBuilder

# Create custom workflow
agent = ScientificWorkflowAgent()
builder = WorkflowBuilder(agent.tool_registry, agent.knowledge_graph)

# Build complex analysis pipeline
workflow = builder.create_workflow([
    "fetch_microwatershed_data",
    "get_fertilizer_shop_locations", 
    "calculate_accessibility_metrics",
    "generate_intervention_map"
])

# Execute with parameters
result = agent.execute_workflow(workflow, {
    "region": "Karnataka",
    "accessibility_threshold": 5.0  # km
})
```

### Spatial Analysis with PostGIS

```python
from src.database.manager import DatabaseManager
from src.tools.spatial import SpatialAnalysis

# Initialize database connection
db = DatabaseManager()
spatial = SpatialAnalysis(db)

# Find watersheds within 10km of fertilizer shops
nearby_watersheds = spatial.find_nearby(
    table1="micro_watersheds",
    table2="fertilizer_shops", 
    distance_km=10,
    region="Karnataka"
)

# Calculate coverage statistics
coverage_stats = spatial.calculate_coverage(
    watersheds=nearby_watersheds,
    metrics=["population", "agricultural_area"]
)
```

---

## 🛠️ Development

### Setting up Development Environment

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd geo_agent
   ./setup.sh
   ```

2. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt  # If it exists
   ```

3. **Run tests**:
   ```bash
   python -m pytest tests/
   ```

### Project Structure Guidelines

- **`src/core/`**: Core system components that other modules depend on
- **`src/tools/`**: Reusable tools and algorithms
- **`src/apis/`**: External API integrations
- **`src/workflows/`**: Workflow management and execution
- **`src/knowledge/`**: Knowledge graph and reasoning
- **`src/database/`**: Database operations and spatial queries
- **`examples/`**: Working examples and demonstrations

### Adding New Tools

1. Create tool class in `src/tools/`
2. Register in `src/tools/registry.py`
3. Add metadata to knowledge graph
4. Write tests in `tests/`

Example:
```python
from src.tools.registry import ToolRegistry, ToolMetadata, ToolType, DataType

@ToolRegistry.register
class NewAnalysisTool:
    metadata = ToolMetadata(
        name="new_analysis",
        description="Performs new type of analysis",
        tool_type=ToolType.ANALYSIS,
        input_types=[DataType.GEOSPATIAL],
        output_types=[DataType.METRICS]
    )
    
    def execute(self, data, **kwargs):
        # Implementation here
        return results
```

---

## 🔧 Troubleshooting

### Common Issues

1. **PostgreSQL Connection Issues**
   ```bash
   # Check if PostgreSQL is running
   pg_ctl status
   
   # Start PostgreSQL (macOS with Homebrew)
   brew services start postgresql
   
   # Verify PostGIS extension
   psql -d geo_agent_db -c "SELECT PostGIS_Version();"
   ```

2. **Python Environment Issues**
   ```bash
   # Recreate virtual environment
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **API Key Issues**
   ```bash
   # Verify .env file exists and has correct format
   cat .env
   
   # Test API connectivity
   python -c "from src.core.config import AgentConfig; print(AgentConfig.from_env())"
   ```

4. **Import Errors**
   ```bash
   # Ensure src is in Python path
   export PYTHONPATH="${PYTHONPATH}:${PWD}/src"
   
   # Or use absolute imports in scripts
   import sys
   sys.path.append('src')
   ```

### Performance Optimization

1. **Database Performance**
   - Ensure proper indexes on spatial columns
   - Use connection pooling for high-load scenarios
   - Configure PostgreSQL memory settings

2. **Caching**
   - Enable caching in `.env`: `ENABLE_CACHING=true`
   - Adjust cache expiry based on data update frequency
   - Monitor cache hit rates

3. **API Rate Limits**
   - Implement exponential backoff
   - Use batch requests where possible
   - Cache frequently accessed data

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Quick Contribution Steps

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and add tests
4. Run tests: `python -m pytest`
5. Submit a pull request

### Areas for Contribution

- 🛠️ **New tools and algorithms**
- 🌐 **Additional API integrations**
- 📊 **Visualization improvements**
- 🧪 **Test coverage expansion**
- 📚 **Documentation and examples**

---

## 📚 Additional Documentation

- [Technical Documentation](TECHNICAL_DOCS.md) - Detailed technical specifications
- [PostgreSQL Integration](POSTGRESQL_INTEGRATION.md) - Database setup and spatial operations
- [API Documentation](docs/api.md) - Complete API reference
- [Tool Development Guide](docs/tools.md) - Creating custom tools
- [Workflow Creation](docs/workflows.md) - Building analysis workflows

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🆘 Support

- **Issues**: Report bugs and request features via GitHub Issues
- **Discussions**: Join community discussions in GitHub Discussions
- **Email**: Contact the maintainers at [rahulkumar665550@gmail.com]

---

## 🙏 Acknowledgments

- **CoRE Stack** for geospatial data APIs
- **PostGIS** for spatial database capabilities
- **LangChain** for LLM integration framework
- **Open source community** for the amazing tools and libraries
