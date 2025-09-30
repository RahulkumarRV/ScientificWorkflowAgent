"""
Tool registry for managing and discovering scientific tools and APIs.

This module maintains a registry of available tools, their capabilities,
and metadata for intelligent tool selection.
"""

import json
import os
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import importlib


class ToolType(Enum):
    """Types of tools available in the registry."""
    DATA_SOURCE = "data_source"
    ANALYSIS = "analysis"
    VISUALIZATION = "visualization"
    PROCESSING = "processing"
    API = "api"
    MODEL = "model"


class DataType(Enum):
    """Types of data that tools can handle."""
    GEOSPATIAL = "geospatial"
    TABULAR = "tabular"
    RASTER = "raster"
    VECTOR = "vector"
    TIME_SERIES = "time_series"
    IMAGE = "image"
    TEXT = "text"


@dataclass
class ToolMetadata:
    """Metadata for a registered tool."""
    name: str
    description: str
    tool_type: ToolType
    input_types: List[DataType]
    output_types: List[DataType]
    domains: List[str]  # Scientific domains
    capabilities: List[str]
    requirements: List[str]  # Dependencies or requirements
    parameters: Dict[str, Any]  # Expected parameters
    examples: List[Dict[str, Any]]
    version: str
    author: str
    documentation_url: Optional[str] = None
    source_url: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        data = asdict(self)
        # Convert enums to strings
        data["tool_type"] = self.tool_type.value
        data["input_types"] = [dt.value for dt in self.input_types]
        data["output_types"] = [dt.value for dt in self.output_types]
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ToolMetadata":
        """Create from dictionary."""
        data["tool_type"] = ToolType(data["tool_type"])
        data["input_types"] = [DataType(dt) for dt in data["input_types"]]
        data["output_types"] = [DataType(dt) for dt in data["output_types"]]
        return cls(**data)


@dataclass
class RegisteredTool:
    """A tool registered in the system."""
    metadata: ToolMetadata
    implementation: Optional[Callable] = None
    module_path: Optional[str] = None
    class_name: Optional[str] = None
    
    def load_implementation(self):
        """Dynamically load the tool implementation."""
        if self.implementation:
            return self.implementation
        
        if self.module_path and self.class_name:
            module = importlib.import_module(self.module_path)
            tool_class = getattr(module, self.class_name)
            self.implementation = tool_class()
            return self.implementation
        
        raise ValueError(f"No implementation available for tool {self.metadata.name}")


class ToolRegistry:
    """Registry for managing scientific tools and their capabilities."""
    
    def __init__(self, registry_file: Optional[str] = None):
        """Initialize the tool registry."""
        self.registry_file = registry_file or "data/tool_registry.json"
        self.tools: Dict[str, RegisteredTool] = {}
        self._load_registry()
        self._register_builtin_tools()
    
    def _load_registry(self):
        """Load tool registry from file."""
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r') as f:
                    data = json.load(f)
                    for tool_name, tool_data in data.items():
                        metadata = ToolMetadata.from_dict(tool_data["metadata"])
                        registered_tool = RegisteredTool(
                            metadata=metadata,
                            module_path=tool_data.get("module_path"),
                            class_name=tool_data.get("class_name")
                        )
                        self.tools[tool_name] = registered_tool
            except Exception as e:
                print(f"Warning: Could not load tool registry: {e}")
    
    def _save_registry(self):
        """Save tool registry to file."""
        os.makedirs(os.path.dirname(self.registry_file), exist_ok=True)
        data = {}
        for tool_name, tool in self.tools.items():
            data[tool_name] = {
                "metadata": tool.metadata.to_dict(),
                "module_path": tool.module_path,
                "class_name": tool.class_name
            }
        
        with open(self.registry_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _register_builtin_tools(self):
        """Register built-in tools."""
        # CoRE Stack API tools
        self.register_tool(
            ToolMetadata(
                name="core_stack_watershed_data",
                description="Fetch micro-watershed data from CoRE Stack API",
                tool_type=ToolType.DATA_SOURCE,
                input_types=[DataType.GEOSPATIAL],
                output_types=[DataType.GEOSPATIAL, DataType.TABULAR],
                domains=["hydrology", "agriculture", "environmental"],
                capabilities=["watershed_analysis", "spatial_data", "land_use"],
                requirements=["core_stack_api_key"],
                parameters={
                    "tehsil": {"type": "string", "required": True},
                    "data_type": {"type": "string", "options": ["rainfall", "runoff", "land_use"]}
                },
                examples=[
                    {"tehsil": "Pune", "data_type": "rainfall"}
                ],
                version="1.0.0",
                author="CoRE Stack Team"
            ),
            module_path="src.apis.core_stack",
            class_name="CoreStackWatershedTool"
        )
        
        # Google Places API tool
        self.register_tool(
            ToolMetadata(
                name="google_places_search",
                description="Search for places using Google Places API",
                tool_type=ToolType.DATA_SOURCE,
                input_types=[DataType.GEOSPATIAL, DataType.TEXT],
                output_types=[DataType.GEOSPATIAL, DataType.TABULAR],
                domains=["spatial", "commerce", "agriculture"],
                capabilities=["location_search", "business_data", "spatial_analysis"],
                requirements=["google_places_api_key"],
                parameters={
                    "query": {"type": "string", "required": True},
                    "location": {"type": "geojson", "required": True},
                    "radius": {"type": "number", "default": 5000}
                },
                examples=[
                    {"query": "fertilizer shop", "location": {"lat": 18.5204, "lng": 73.8567}}
                ],
                version="1.0.0",
                author="Geo Agent Team"
            ),
            module_path="src.apis.external",
            class_name="GooglePlacesTool"
        )
        
        # Geospatial analysis tools
        self.register_tool(
            ToolMetadata(
                name="spatial_intersection",
                description="Perform spatial intersection analysis between geometries",
                tool_type=ToolType.ANALYSIS,
                input_types=[DataType.GEOSPATIAL, DataType.VECTOR],
                output_types=[DataType.GEOSPATIAL, DataType.TABULAR],
                domains=["spatial", "gis", "environmental"],
                capabilities=["spatial_analysis", "intersection", "geometry_operations"],
                requirements=["geopandas", "shapely"],
                parameters={
                    "layer1": {"type": "geodataframe", "required": True},
                    "layer2": {"type": "geodataframe", "required": True},
                    "operation": {"type": "string", "default": "intersection"}
                },
                examples=[
                    {"operation": "intersection"}
                ],
                version="1.0.0",
                author="Geo Agent Team"
            ),
            module_path="src.tools.spatial",
            class_name="SpatialIntersectionTool"
        )
        
        # Distance analysis tool
        self.register_tool(
            ToolMetadata(
                name="distance_analysis",
                description="Calculate distances and accessibility metrics",
                tool_type=ToolType.ANALYSIS,
                input_types=[DataType.GEOSPATIAL],
                output_types=[DataType.TABULAR, DataType.GEOSPATIAL],
                domains=["spatial", "accessibility", "transportation"],
                capabilities=["distance_calculation", "accessibility", "ranking"],
                requirements=["geopandas", "shapely"],
                parameters={
                    "origins": {"type": "geodataframe", "required": True},
                    "destinations": {"type": "geodataframe", "required": True},
                    "method": {"type": "string", "default": "euclidean"}
                },
                examples=[
                    {"method": "euclidean"}
                ],
                version="1.0.0",
                author="Geo Agent Team"
            ),
            module_path="src.tools.spatial",
            class_name="DistanceAnalysisTool"
        )
    
    def register_tool(self, 
                     metadata: ToolMetadata, 
                     implementation: Optional[Callable] = None,
                     module_path: Optional[str] = None,
                     class_name: Optional[str] = None):
        """Register a new tool in the registry."""
        tool = RegisteredTool(
            metadata=metadata,
            implementation=implementation,
            module_path=module_path,
            class_name=class_name
        )
        self.tools[metadata.name] = tool
        self._save_registry()
    
    def get_tool(self, name: str) -> Optional[RegisteredTool]:
        """Get a tool by name."""
        return self.tools.get(name)
    
    def list_tools(self, 
                   domain: Optional[str] = None,
                   tool_type: Optional[ToolType] = None,
                   input_type: Optional[DataType] = None,
                   output_type: Optional[DataType] = None) -> List[Dict[str, Any]]:
        """List tools with optional filtering."""
        filtered_tools = []
        
        for tool in self.tools.values():
            # Apply filters
            if domain and domain not in tool.metadata.domains:
                continue
            if tool_type and tool.metadata.tool_type != tool_type:
                continue
            if input_type and input_type not in tool.metadata.input_types:
                continue
            if output_type and output_type not in tool.metadata.output_types:
                continue
            
            filtered_tools.append(tool.metadata.to_dict())
        
        return filtered_tools
    
    def find_tools_by_capability(self, capabilities: List[str]) -> List[RegisteredTool]:
        """Find tools that have specific capabilities."""
        matching_tools = []
        
        for tool in self.tools.values():
            if any(cap in tool.metadata.capabilities for cap in capabilities):
                matching_tools.append(tool)
        
        return matching_tools
    
    def get_compatible_tools(self, input_data_type: DataType) -> List[RegisteredTool]:
        """Get tools that can process a specific data type."""
        compatible = []
        
        for tool in self.tools.values():
            if input_data_type in tool.metadata.input_types:
                compatible.append(tool)
        
        return compatible
    
    def validate_tool_chain(self, tool_names: List[str]) -> Dict[str, Any]:
        """Validate that a sequence of tools can be chained together."""
        if not tool_names:
            return {"valid": False, "error": "No tools provided"}
        
        tools = [self.get_tool(name) for name in tool_names]
        if None in tools:
            missing = [name for name, tool in zip(tool_names, tools) if tool is None]
            return {"valid": False, "error": f"Tools not found: {missing}"}
        
        # Check data type compatibility
        for i in range(len(tools) - 1):
            current_tool = tools[i]
            next_tool = tools[i + 1]
            
            # Check if output of current tool can be input to next tool
            compatible = any(
                output_type in next_tool.metadata.input_types
                for output_type in current_tool.metadata.output_types
            )
            
            if not compatible:
                return {
                    "valid": False,
                    "error": f"Incompatible data types between {current_tool.metadata.name} and {next_tool.metadata.name}"
                }
        
        return {"valid": True, "tools": [tool.metadata.to_dict() for tool in tools]}
    
    def get_tool_statistics(self) -> Dict[str, Any]:
        """Get statistics about the tool registry."""
        stats = {
            "total_tools": len(self.tools),
            "by_type": {},
            "by_domain": {},
            "data_types": {
                "input": {},
                "output": {}
            }
        }
        
        for tool in self.tools.values():
            # Tool type stats
            tool_type = tool.metadata.tool_type.value
            stats["by_type"][tool_type] = stats["by_type"].get(tool_type, 0) + 1
            
            # Domain stats
            for domain in tool.metadata.domains:
                stats["by_domain"][domain] = stats["by_domain"].get(domain, 0) + 1
            
            # Data type stats
            for input_type in tool.metadata.input_types:
                input_type_str = input_type.value
                stats["data_types"]["input"][input_type_str] = stats["data_types"]["input"].get(input_type_str, 0) + 1
            
            for output_type in tool.metadata.output_types:
                output_type_str = output_type.value
                stats["data_types"]["output"][output_type_str] = stats["data_types"]["output"].get(output_type_str, 0) + 1
        
        return stats