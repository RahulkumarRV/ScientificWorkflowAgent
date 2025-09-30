# Scientific Workflow Agent System - Technical Documentation

## System Architecture Overview

This document provides a comprehensive technical overview of the Scientific Workflow Agent System, an intelligent agentic system that automatically builds scientific workflows by combining data from the CoRE stack with external APIs and algorithms.

## Core Design Principles

1. **Modularity**: Each component is designed as a separate module with clear interfaces
2. **Extensibility**: New tools, APIs, and workflows can be easily added
3. **Safety-First**: Built-in validation and safety checks at every step
4. **Async-First**: Efficient handling of API calls and long-running operations
5. **Knowledge-Driven**: Intelligent tool selection using knowledge graphs

## Component Architecture

### 1. Core Agent System (`src/core/`)

**`agent.py`** - Main orchestration engine
- `ScientificWorkflowAgent`: Primary class that coordinates all operations
- Query parsing and intent extraction
- Tool discovery and workflow construction
- Result synthesis and insight generation

**`config.py`** - Configuration management
- `AgentConfig`: Main configuration class with environment variable support
- Separate configs for LLM, APIs, databases, and workflows
- Validation and error handling

### 2. Tool System (`src/tools/`)

**`registry.py`** - Tool management
- `ToolRegistry`: Central registry for all available tools
- `ToolMetadata`: Rich metadata for intelligent tool selection
- Tool validation and compatibility checking

**`spatial.py`** - Geospatial analysis tools
- `SpatialIntersectionTool`: Geometric operations and spatial analysis
- `DistanceAnalysisTool`: Accessibility and proximity analysis
- `SpatialAggregationTool`: Zonal statistics and aggregation

**`analysis.py`** - Statistical analysis tools
- `StatisticalAnalysisTool`: Descriptive and inferential statistics
- `ResultsSynthesizer`: Insight generation and report creation

**`visualization.py`** - Data visualization tools
- `MapVisualizer`: Interactive maps with Folium and Plotly
- `ChartVisualizer`: Statistical charts and plots

### 3. Workflow System (`src/workflows/`)

**`builder.py`** - Workflow construction
- `WorkflowBuilder`: Intelligent workflow construction from natural language
- `Workflow`: Workflow representation with validation
- `WorkflowStep`: Individual workflow step with dependencies

**`executor.py`** - Workflow execution
- `WorkflowExecutor`: Async execution engine with error handling
- `ExecutionContext`: State management during execution
- Caching, timeout handling, and result collection

### 4. API Integration (`src/apis/`)

**`core_stack.py`** - CoRE Stack integration
- `CoreStackAPI`: Complete API client for CoRE Stack services
- Watershed, rainfall, land use, tree cover, and drought data
- Async operations with retry logic and rate limiting

**`external.py`** - External API integrations
- `GooglePlacesAPI`: Google Places integration for location services
- `EcoregionsTreeFinderAPI`: Native species database integration
- `ExternalAPIManager`: Unified manager for all external APIs

### 5. Knowledge System (`src/knowledge/`)

**`graph.py`** - Knowledge graph implementation
- `KnowledgeGraph`: NetworkX-based knowledge representation
- Tool discovery based on domains, data types, and capabilities
- Similarity-based ranking using TF-IDF and cosine similarity
- Workflow improvement suggestions

### 6. Safety System (`src/safety/`)

**`validator.py`** - Safety and compliance validation
- `SafetyValidator`: Comprehensive workflow validation
- Data privacy, security, and resource usage checks
- Safety guidelines and recommendations

### 7. Utilities (`src/utils/`)

**`logging.py`** - Logging configuration
**`caching.py`** - File-based caching system

## Key Features Implementation

### 1. Agentic Workflow Construction

The system uses a multi-step process inspired by the SciToolAgent paper:

1. **Query Parsing**: Natural language queries are parsed using LLMs to extract:
   - Research intent and objectives
   - Required data sources and types
   - Spatial and temporal scope
   - Expected outputs

2. **Tool Discovery**: The knowledge graph finds relevant tools based on:
   - Scientific domains
   - Data type compatibility
   - Required capabilities
   - Previous usage patterns

3. **Workflow Building**: The builder creates a DAG of steps:
   - Data acquisition from multiple sources
   - Analysis and processing steps
   - Result synthesis and visualization
   - Validation and quality checks

4. **Safe Execution**: The executor runs workflows with:
   - Dependency resolution
   - Error handling and recovery
   - Resource monitoring
   - Result caching

### 2. API Integration Architecture

**CoRE Stack Integration**:
- Async HTTP client with retry logic
- Comprehensive endpoint coverage
- Geospatial data handling with GeoPandas
- Automatic coordinate system handling

**External API Management**:
- Unified interface for multiple APIs
- Rate limiting and quota management
- Data format standardization
- Error handling and fallbacks

### 3. Knowledge Graph Implementation

The system uses a hybrid approach:
- **Structural Knowledge**: Predefined relationships between domains, tools, and use cases
- **Dynamic Learning**: TF-IDF vectorization for similarity-based matching
- **Context Awareness**: Query-specific tool ranking and selection

### 4. Safety and Validation

Multi-layer safety system:
- **Input Validation**: Query and parameter sanitization
- **Resource Limits**: Memory, time, and network usage monitoring
- **Data Privacy**: Sensitive data detection and protection
- **API Security**: Key management and secure communication

## Example Use Cases

### 1. Fertilizer Accessibility Analysis

```python
query = """
Analyze the accessibility of fertilizer shops for micro-watersheds in Pune tehsil.
Intersect micro-watershed boundaries with locations of fertilizer shops within 10km radius.
Rank watersheds based on their proximity to fertilizer shops and calculate accessibility scores.
"""

# System automatically:
# 1. Fetches watershed data from CoRE Stack
# 2. Searches for fertilizer shops via Google Places
# 3. Performs spatial intersection analysis
# 4. Calculates distance metrics and accessibility scores
# 5. Generates ranking and recommendations
```

### 2. Forest Restoration Planning

```python
query = """
Identify areas with high forest degradation in Western Ghats region and recommend
native tree species suitable for restoration. Combine forest loss data with 
EcoregionsTreeFinder database to match species to local ecological conditions.
"""

# System automatically:
# 1. Retrieves forest cover data from CoRE Stack
# 2. Identifies degraded areas using change detection
# 3. Queries EcoregionsTreeFinder for native species
# 4. Matches species to site conditions
# 5. Generates restoration recommendations
```

### 3. STACD DAG Generation

```python
dag_query = """
Create a STACD DAG for monthly agricultural risk assessment that:
1. Fetches rainfall and drought data from CoRE stack
2. Analyzes cropping intensity changes
3. Calculates risk scores for each micro-watershed
4. Generates alerts for high-risk areas
5. Creates visualization dashboard
"""

# System generates Apache Airflow DAG with:
# - Scheduled data fetching tasks
# - Analysis pipeline steps
# - Alert generation logic
# - Dashboard update tasks
```

## Deployment and Configuration

### Environment Setup

1. **Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configuration**:
   ```bash
   cp .env.example .env
   # Edit .env with API keys and settings
   ```

3. **Validation**:
   ```bash
   python test_structure.py  # Structure validation
   python test_basic.py      # Functional tests (requires dependencies)
   ```

### API Key Requirements

- **CoRE Stack API**: Register at https://dashboard.core-stack.org/
- **Google Places API**: Google Cloud Console
- **OpenAI/Anthropic**: For LLM functionality (optional for basic features)

### Directory Structure

```
geo_agent/
├── src/                    # Core system code
│   ├── core/              # Agent and configuration
│   ├── tools/             # Analysis tools
│   ├── workflows/         # Workflow system
│   ├── apis/              # API integrations
│   ├── knowledge/         # Knowledge graph
│   ├── safety/            # Safety validation
│   └── utils/             # Utilities
├── examples/              # Usage examples
├── data/                  # Data storage (created at runtime)
├── logs/                  # Log files (created at runtime)
├── cache/                 # Cache storage (created at runtime)
└── docs/                  # Documentation
```

## Extension Points

### Adding New Tools

1. **Create Tool Class**:
   ```python
   class MyAnalysisTool:
       async def execute(self, parameters):
           # Tool implementation
           return {"success": True, "data": result}
   ```

2. **Register Tool**:
   ```python
   registry.register_tool(
       ToolMetadata(
           name="my_analysis_tool",
           description="Custom analysis tool",
           tool_type=ToolType.ANALYSIS,
           # ... other metadata
       ),
       implementation=MyAnalysisTool()
   )
   ```

### Adding New APIs

1. **Create API Client**:
   ```python
   class MyDataAPI:
       async def fetch_data(self, params):
           # API implementation
           return data
   ```

2. **Integrate with Manager**:
   ```python
   # Add to ExternalAPIManager or create dedicated manager
   ```

### Adding New Workflow Types

1. **Extend WorkflowBuilder**:
   ```python
   def build_custom_workflow(self, query, params):
       # Custom workflow logic
       return workflow
   ```

2. **Update Knowledge Graph**:
   ```python
   # Add new domains, use cases, or tool relationships
   ```

## Performance Considerations

### Scalability

- **Async Operations**: All I/O operations are asynchronous
- **Caching**: Intelligent caching reduces API calls
- **Parallel Execution**: Independent workflow steps run in parallel
- **Resource Monitoring**: Built-in resource usage tracking

### Optimization Strategies

- **Data Preprocessing**: Cache and preprocess frequently used datasets
- **API Optimization**: Batch requests and use efficient endpoints
- **Memory Management**: Stream large datasets and clean up resources
- **Network Optimization**: Connection pooling and retry strategies

## Security and Privacy

### Data Protection

- **API Key Security**: Environment variable storage, no hardcoding
- **Data Anonymization**: Automatic detection and protection of sensitive data
- **Access Controls**: Configurable API access and rate limiting
- **Audit Logging**: Comprehensive logging of all operations

### Compliance

- **Data Retention**: Configurable data retention policies
- **Privacy Regulations**: GDPR/privacy-aware data handling
- **Security Scanning**: Built-in security validation
- **Safe Defaults**: Conservative default settings

## Future Roadmap

### Short Term (Next Release)

1. **Enhanced LLM Integration**: Better prompt engineering and reasoning
2. **More API Integrations**: Weather services, satellite data providers
3. **Advanced Visualizations**: 3D maps, time-series animations
4. **Workflow Templates**: Pre-built workflows for common use cases

### Medium Term

1. **Machine Learning Integration**: Automated model training and deployment
2. **Real-time Processing**: Stream processing capabilities
3. **Collaborative Features**: Multi-user workflows and sharing
4. **Cloud Deployment**: Docker containers and cloud platforms

### Long Term

1. **AI-Driven Discovery**: Autonomous hypothesis generation
2. **Federated Learning**: Distributed model training across institutions
3. **Semantic Web Integration**: Linked data and ontology support
4. **Domain-Specific Languages**: Custom DSLs for different scientific fields

## Contributing

### Development Setup

1. Fork the repository
2. Create feature branch: `git checkout -b feature/my-feature`
3. Follow coding standards and add tests
4. Submit pull request with detailed description

### Code Standards

- **Python Style**: Follow PEP 8 with Black formatter
- **Documentation**: Comprehensive docstrings and type hints
- **Testing**: Unit tests for all new functionality
- **Error Handling**: Comprehensive error handling and logging

### Areas for Contribution

1. **New Tool Implementations**: Domain-specific analysis tools
2. **API Integrations**: Additional data sources and services
3. **Visualization Enhancements**: New chart types and interactive features
4. **Performance Optimizations**: Caching, parallel processing, algorithms
5. **Documentation**: Tutorials, examples, and guides

## Support and Community

- **GitHub Issues**: Bug reports and feature requests
- **Documentation**: Comprehensive guides and examples
- **Examples**: Real-world use cases and tutorials
- **Community**: CoRE Stack Google Group for discussions

---

This technical documentation provides the foundation for understanding, using, and extending the Scientific Workflow Agent System. The system represents a significant step forward in making scientific computing more accessible and automated while maintaining safety and reliability standards.