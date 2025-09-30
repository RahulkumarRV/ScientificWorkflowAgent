"""
Workflow builder for constructing scientific analysis workflows.

This module creates workflows by combining tools, data sources, and analysis
steps based on the parsed query and available tools.
"""

import json
import uuid
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import networkx as nx

from ..tools.registry import ToolRegistry, RegisteredTool
from ..knowledge.graph import KnowledgeGraph


@dataclass
class WorkflowStep:
    """A single step in a workflow."""
    id: str
    tool_name: str
    parameters: Dict[str, Any]
    inputs: List[str]  # IDs of previous steps whose outputs are inputs
    outputs: List[str]  # Names of outputs this step produces
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class WorkflowMetadata:
    """Metadata for a workflow."""
    id: str
    name: str
    description: str
    created_at: datetime
    domains: List[str]
    input_requirements: List[str]
    expected_outputs: List[str]
    estimated_runtime: Optional[int] = None  # seconds
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data


class Workflow:
    """A scientific analysis workflow."""
    
    def __init__(self, metadata: WorkflowMetadata, steps: List[WorkflowStep]):
        """Initialize a workflow."""
        self.metadata = metadata
        self.steps = steps
        self._validate_workflow()
    
    def _validate_workflow(self):
        """Validate that the workflow is well-formed."""
        step_ids = {step.id for step in self.steps}
        
        for step in self.steps:
            # Check that all input references exist
            for input_id in step.inputs:
                if input_id != "initial" and input_id not in step_ids:
                    raise ValueError(f"Step {step.id} references non-existent input {input_id}")
    
    def get_execution_order(self) -> List[WorkflowStep]:
        """Get steps in execution order using topological sort."""
        graph = nx.DiGraph()
        
        # Add all steps as nodes
        for step in self.steps:
            graph.add_node(step.id, step=step)
        
        # Add edges based on dependencies
        for step in self.steps:
            for input_id in step.inputs:
                if input_id != "initial":
                    graph.add_edge(input_id, step.id)
        
        # Topological sort
        try:
            execution_order = list(nx.topological_sort(graph))
            return [graph.nodes[step_id]['step'] for step_id in execution_order]
        except nx.NetworkXError as e:
            raise ValueError(f"Workflow contains cycles: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert workflow to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "steps": [step.to_dict() for step in self.steps]
        }
    
    def to_stacd_dag(self) -> Dict[str, Any]:
        """Convert workflow to STACD DAG format."""
        dag_structure = {
            "dag_id": f"scientific_workflow_{self.metadata.id}",
            "description": self.metadata.description,
            "schedule_interval": None,  # On-demand execution
            "start_date": datetime.now().isoformat(),
            "catchup": False,
            "tags": self.metadata.domains,
            "tasks": []
        }
        
        for step in self.steps:
            task = {
                "task_id": step.id,
                "operator": "PythonOperator",
                "python_callable": f"execute_tool_{step.tool_name}",
                "op_kwargs": step.parameters,
                "depends_on": step.inputs if step.inputs != ["initial"] else [],
                "description": step.description
            }
            dag_structure["tasks"].append(task)
        
        return dag_structure


class WorkflowBuilder:
    """Builder for constructing scientific workflows."""
    
    def __init__(self, tool_registry: ToolRegistry, knowledge_graph: KnowledgeGraph):
        """Initialize the workflow builder."""
        self.tool_registry = tool_registry
        self.knowledge_graph = knowledge_graph
    
    async def build_workflow(self, 
                           query: Dict[str, Any],
                           available_tools: List[Dict[str, Any]],
                           apis: Dict[str, Any]) -> Workflow:
        """
        Build a workflow based on the parsed query and available tools.
        
        Args:
            query: Parsed query with intent and requirements
            available_tools: List of relevant tools
            apis: Available API instances
            
        Returns:
            Constructed workflow
        """
        workflow_id = str(uuid.uuid4())
        
        # Create workflow metadata
        metadata = WorkflowMetadata(
            id=workflow_id,
            name=f"Analysis: {query.get('intent', 'Scientific Analysis')}",
            description=query.get('intent', 'Automated scientific analysis workflow'),
            created_at=datetime.now(),
            domains=query.get('domains', []),
            input_requirements=query.get('data_sources', []),
            expected_outputs=query.get('output_types', [])
        )
        
        # Build workflow steps
        steps = await self._build_workflow_steps(query, available_tools, apis)
        
        return Workflow(metadata=metadata, steps=steps)
    
    async def _build_workflow_steps(self, 
                                  query: Dict[str, Any],
                                  available_tools: List[Dict[str, Any]],
                                  apis: Dict[str, Any]) -> List[WorkflowStep]:
        """Build the sequence of workflow steps."""
        steps = []
        current_data_types = set()
        
        # Step 1: Data acquisition
        data_steps = await self._create_data_acquisition_steps(query, apis)
        steps.extend(data_steps)
        
        # Update current data types based on data acquisition
        for step in data_steps:
            tool_metadata = self._get_tool_metadata(step.tool_name)
            if tool_metadata:
                current_data_types.update(tool_metadata.get('output_types', []))
        
        # Step 2: Data processing and analysis
        analysis_steps = await self._create_analysis_steps(
            query, available_tools, current_data_types, data_steps
        )
        steps.extend(analysis_steps)
        
        # Step 3: Results synthesis and visualization
        synthesis_steps = await self._create_synthesis_steps(
            query, analysis_steps
        )
        steps.extend(synthesis_steps)
        
        return steps
    
    async def _create_data_acquisition_steps(self, 
                                           query: Dict[str, Any],
                                           apis: Dict[str, Any]) -> List[WorkflowStep]:
        """Create steps for acquiring data from various sources."""
        steps = []
        
        # Determine required data sources
        data_sources = query.get('data_sources', [])
        spatial_scope = query.get('spatial_scope')
        
        # CoRE Stack data acquisition
        if any(ds in ['watersheds', 'rainfall', 'land_use', 'tree_cover'] for ds in data_sources):
            core_step = WorkflowStep(
                id=f"core_data_{len(steps)}",
                tool_name="core_stack_watershed_data",
                parameters={
                    "tehsil": spatial_scope or "default_tehsil",
                    "data_type": "watersheds"
                },
                inputs=["initial"],
                outputs=["watershed_data"],
                description="Fetch micro-watershed data from CoRE Stack"
            )
            steps.append(core_step)
        
        # External places data (if needed for accessibility analysis)
        intent = query.get('intent', '').lower()
        if any(keyword in intent for keyword in ['fertilizer', 'shop', 'access', 'distance']):
            places_step = WorkflowStep(
                id=f"places_data_{len(steps)}",
                tool_name="google_places_search",
                parameters={
                    "query": "fertilizer shop",
                    "location": {"lat": 18.5204, "lng": 73.8567},  # Default location
                    "radius": 10000
                },
                inputs=["initial"],
                outputs=["places_data"],
                description="Search for fertilizer shops using Google Places"
            )
            steps.append(places_step)
        
        # Species data (if needed for restoration analysis)
        if any(keyword in intent for keyword in ['forest', 'tree', 'species', 'restoration']):
            species_step = WorkflowStep(
                id=f"species_data_{len(steps)}",
                tool_name="species_recommendation",
                parameters={
                    "location": {"lat": 18.5204, "lng": 73.8567},
                    "site_conditions": {}
                },
                inputs=["initial"],
                outputs=["species_data"],
                description="Get native species recommendations"
            )
            steps.append(species_step)
        
        return steps
    
    async def _create_analysis_steps(self, 
                                   query: Dict[str, Any],
                                   available_tools: List[Dict[str, Any]],
                                   current_data_types: set,
                                   data_steps: List[WorkflowStep]) -> List[WorkflowStep]:
        """Create analysis steps based on query intent."""
        steps = []
        intent = query.get('intent', '').lower()
        
        # Spatial intersection analysis
        if len(data_steps) >= 2:  # Multiple data sources to intersect
            intersection_step = WorkflowStep(
                id=f"spatial_intersection_{len(steps)}",
                tool_name="spatial_intersection",
                parameters={
                    "layer1": data_steps[0].outputs[0],
                    "layer2": data_steps[1].outputs[0],
                    "operation": "intersection"
                },
                inputs=[data_steps[0].id, data_steps[1].id],
                outputs=["intersection_result"],
                description="Perform spatial intersection analysis"
            )
            steps.append(intersection_step)
        
        # Distance analysis (for accessibility studies)
        if any(keyword in intent for keyword in ['distance', 'access', 'nearest', 'proximity']):
            distance_step = WorkflowStep(
                id=f"distance_analysis_{len(steps)}",
                tool_name="distance_analysis",
                parameters={
                    "origins": data_steps[0].outputs[0] if data_steps else "watershed_data",
                    "destinations": data_steps[1].outputs[0] if len(data_steps) > 1 else "places_data",
                    "method": "euclidean"
                },
                inputs=[step.id for step in data_steps[-2:]] if len(data_steps) >= 2 else [data_steps[0].id] if data_steps else ["initial"],
                outputs=["distance_results"],
                description="Calculate distances and accessibility metrics"
            )
            steps.append(distance_step)
        
        # Statistical analysis
        if any(keyword in intent for keyword in ['rank', 'compare', 'analyze', 'statistics']):
            stats_step = WorkflowStep(
                id=f"statistical_analysis_{len(steps)}",
                tool_name="statistical_analysis",
                parameters={
                    "data": steps[-1].outputs[0] if steps else data_steps[-1].outputs[0],
                    "analysis_type": "ranking"
                },
                inputs=[steps[-1].id if steps else data_steps[-1].id],
                outputs=["statistical_results"],
                description="Perform statistical analysis and ranking"
            )
            steps.append(stats_step)
        
        return steps
    
    async def _create_synthesis_steps(self, 
                                    query: Dict[str, Any],
                                    analysis_steps: List[WorkflowStep]) -> List[WorkflowStep]:
        """Create steps for result synthesis and visualization."""
        steps = []
        
        if analysis_steps:
            # Results synthesis
            synthesis_step = WorkflowStep(
                id=f"results_synthesis_{len(steps)}",
                tool_name="results_synthesizer",
                parameters={
                    "input_data": analysis_steps[-1].outputs[0],
                    "query_intent": query.get('intent', ''),
                    "output_format": "report"
                },
                inputs=[analysis_steps[-1].id],
                outputs=["synthesis_results"],
                description="Synthesize analysis results and generate insights"
            )
            steps.append(synthesis_step)
            
            # Visualization
            viz_step = WorkflowStep(
                id=f"visualization_{len(steps)}",
                tool_name="map_visualizer",
                parameters={
                    "data": synthesis_step.outputs[0],
                    "map_type": "interactive",
                    "include_legend": True
                },
                inputs=[synthesis_step.id],
                outputs=["visualization"],
                description="Create interactive map visualization"
            )
            steps.append(viz_step)
        
        return steps
    
    def _get_tool_metadata(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a tool."""
        tool = self.tool_registry.get_tool(tool_name)
        if tool:
            return tool.metadata.to_dict()
        return None
    
    def build_stacd_dag(self, 
                       query: str, 
                       base_dag: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Build or modify a STACD DAG based on the query.
        
        Args:
            query: Description of desired DAG modifications
            base_dag: Optional existing DAG to modify
            
        Returns:
            New or modified STACD DAG specification
        """
        if base_dag:
            return self._modify_existing_dag(query, base_dag)
        else:
            return self._create_new_dag(query)
    
    def _create_new_dag(self, query: str) -> Dict[str, Any]:
        """Create a new STACD DAG from scratch."""
        dag_id = f"custom_dag_{str(uuid.uuid4())[:8]}"
        
        # Parse query to understand requirements
        dag_structure = {
            "dag_id": dag_id,
            "description": f"Custom scientific workflow: {query}",
            "schedule_interval": None,
            "start_date": datetime.now().isoformat(),
            "tags": ["custom", "scientific", "automated"],
            "tasks": []
        }
        
        # Create basic task structure based on query
        if "data" in query.lower():
            data_task = {
                "task_id": "data_acquisition",
                "operator": "PythonOperator",
                "python_callable": "acquire_data",
                "description": "Acquire necessary data for analysis"
            }
            dag_structure["tasks"].append(data_task)
        
        if "analysis" in query.lower() or "analyze" in query.lower():
            analysis_task = {
                "task_id": "data_analysis",
                "operator": "PythonOperator",
                "python_callable": "perform_analysis",
                "depends_on": ["data_acquisition"] if dag_structure["tasks"] else [],
                "description": "Perform data analysis"
            }
            dag_structure["tasks"].append(analysis_task)
        
        if "visualiz" in query.lower() or "plot" in query.lower():
            viz_task = {
                "task_id": "visualization",
                "operator": "PythonOperator",
                "python_callable": "create_visualization",
                "depends_on": ["data_analysis"] if len(dag_structure["tasks"]) > 1 else dag_structure["tasks"][-1]["task_id"] if dag_structure["tasks"] else [],
                "description": "Create visualizations"
            }
            dag_structure["tasks"].append(viz_task)
        
        return dag_structure
    
    def _modify_existing_dag(self, query: str, base_dag: Dict) -> Dict[str, Any]:
        """Modify an existing STACD DAG based on the query."""
        modified_dag = base_dag.copy()
        
        # Parse modification query
        if "add" in query.lower():
            # Add new task
            new_task = {
                "task_id": f"new_task_{len(modified_dag.get('tasks', []))}",
                "operator": "PythonOperator",
                "python_callable": "new_functionality",
                "description": f"Added task: {query}"
            }
            modified_dag.setdefault("tasks", []).append(new_task)
        
        elif "replace" in query.lower() or "substitute" in query.lower():
            # Find and replace existing task
            # This would require more sophisticated parsing
            pass
        
        elif "optimize" in query.lower():
            # Suggest optimizations
            modified_dag["optimized"] = True
            modified_dag["optimization_suggestions"] = [
                "Consider parallel execution for independent tasks",
                "Add caching for frequently accessed data",
                "Implement retry logic for external API calls"
            ]
        
        return modified_dag
    
    def suggest_workflow_improvements(self, workflow: Workflow) -> List[Dict[str, Any]]:
        """Suggest improvements to an existing workflow."""
        suggestions = []
        
        # Use knowledge graph for suggestions
        kg_suggestions = self.knowledge_graph.suggest_workflow_improvements(
            workflow.to_dict()
        )
        suggestions.extend(kg_suggestions)
        
        # Add builder-specific suggestions
        steps = workflow.get_execution_order()
        
        # Check for missing error handling
        if not any("error_handling" in step.parameters for step in steps):
            suggestions.append({
                "type": "error_handling",
                "description": "Add error handling and retry logic",
                "priority": "high"
            })
        
        # Check for missing validation
        if not any("validation" in step.tool_name for step in steps):
            suggestions.append({
                "type": "data_validation",
                "description": "Add data quality validation steps",
                "priority": "medium"
            })
        
        # Check for parallelization opportunities
        parallel_opportunities = self._find_parallel_opportunities(steps)
        if parallel_opportunities:
            suggestions.append({
                "type": "parallelization",
                "description": f"Steps {parallel_opportunities} can be run in parallel",
                "priority": "medium"
            })
        
        return suggestions
    
    def _find_parallel_opportunities(self, steps: List[WorkflowStep]) -> List[str]:
        """Find steps that can be executed in parallel."""
        parallel_steps = []
        
        for i, step in enumerate(steps):
            for j, other_step in enumerate(steps[i+1:], i+1):
                # Check if steps are independent
                if (step.id not in other_step.inputs and 
                    other_step.id not in step.inputs and
                    not any(output in other_step.inputs for output in step.outputs) and
                    not any(output in step.inputs for output in other_step.outputs)):
                    parallel_steps.extend([step.id, other_step.id])
        
        return list(set(parallel_steps))