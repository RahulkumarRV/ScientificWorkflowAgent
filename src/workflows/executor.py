"""
Workflow executor for running scientific analysis workflows.

This module handles the execution of workflows, managing tool calls,
data flow, error handling, and result collection.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import traceback
import json

from .builder import Workflow, WorkflowStep
from ..core.config import AgentConfig
from ..tools.registry import ToolRegistry
from ..utils.caching import WorkflowCache


class ExecutionContext:
    """Context for workflow execution."""
    
    def __init__(self):
        """Initialize execution context."""
        self.data_store: Dict[str, Any] = {}
        self.step_results: Dict[str, Dict[str, Any]] = {}
        self.execution_log: List[Dict[str, Any]] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
    def store_data(self, key: str, data: Any):
        """Store data in the context."""
        self.data_store[key] = data
        
    def get_data(self, key: str) -> Any:
        """Retrieve data from the context."""
        return self.data_store.get(key)
        
    def log_step(self, step_id: str, status: str, message: str, data: Any = None):
        """Log a step execution."""
        log_entry = {
            "step_id": step_id,
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        self.execution_log.append(log_entry)
        
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get execution summary."""
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
        else:
            duration = None
            
        return {
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": duration,
            "total_steps": len(self.step_results),
            "successful_steps": len([r for r in self.step_results.values() if r.get("success", False)]),
            "failed_steps": len([r for r in self.step_results.values() if not r.get("success", True)]),
            "data_outputs": list(self.data_store.keys())
        }


class WorkflowExecutor:
    """Executor for scientific workflows."""
    
    def __init__(self, config: AgentConfig):
        """Initialize the workflow executor."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.cache = WorkflowCache() if config.workflow.enable_caching else None
        
        # Tool implementations
        self.tool_implementations = {}
        self._register_builtin_tools()
        
    def _register_builtin_tools(self):
        """Register built-in tool implementations."""
        # Import and register tool implementations
        from ..tools.spatial import SpatialIntersectionTool, DistanceAnalysisTool
        from ..tools.analysis import StatisticalAnalysisTool, ResultsSynthesizer
        from ..tools.visualization import MapVisualizer
        
        self.tool_implementations = {
            "spatial_intersection": SpatialIntersectionTool(),
            "distance_analysis": DistanceAnalysisTool(),
            "statistical_analysis": StatisticalAnalysisTool(),
            "results_synthesizer": ResultsSynthesizer(),
            "map_visualizer": MapVisualizer()
        }
    
    async def execute(self, workflow: Workflow) -> Dict[str, Any]:
        """
        Execute a workflow and return results.
        
        Args:
            workflow: The workflow to execute
            
        Returns:
            Execution results including data, logs, and summary
        """
        context = ExecutionContext()
        context.start_time = datetime.now()
        
        self.logger.info(f"Starting execution of workflow: {workflow.metadata.name}")
        
        try:
            # Get execution order
            execution_order = workflow.get_execution_order()
            
            # Execute steps in order
            for step in execution_order:
                await self._execute_step(step, context)
                
                # Check for timeout
                if context.start_time:
                    elapsed = (datetime.now() - context.start_time).total_seconds()
                    if elapsed > self.config.workflow.timeout:
                        raise TimeoutError(f"Workflow execution exceeded timeout of {self.config.workflow.timeout} seconds")
            
            context.end_time = datetime.now()
            
            # Prepare results
            results = {
                "workflow_id": workflow.metadata.id,
                "success": True,
                "data": context.data_store,
                "step_results": context.step_results,
                "execution_log": context.execution_log,
                "summary": context.get_execution_summary()
            }
            
            self.logger.info(f"Workflow execution completed successfully in {results['summary']['duration_seconds']:.2f} seconds")
            
            return results
            
        except Exception as e:
            context.end_time = datetime.now()
            error_message = f"Workflow execution failed: {str(e)}"
            self.logger.error(error_message, exc_info=True)
            
            return {
                "workflow_id": workflow.metadata.id,
                "success": False,
                "error": error_message,
                "traceback": traceback.format_exc(),
                "data": context.data_store,
                "step_results": context.step_results,
                "execution_log": context.execution_log,
                "summary": context.get_execution_summary()
            }
    
    async def _execute_step(self, step: WorkflowStep, context: ExecutionContext):
        """Execute a single workflow step."""
        self.logger.info(f"Executing step: {step.id} ({step.tool_name})")
        context.log_step(step.id, "starting", f"Starting execution of {step.tool_name}")
        
        try:
            # Prepare step inputs
            step_inputs = await self._prepare_step_inputs(step, context)
            
            # Check cache if enabled
            cache_key = None
            if self.cache:
                cache_key = self._generate_cache_key(step, step_inputs)
                cached_result = await self.cache.get(cache_key)
                if cached_result:
                    self.logger.info(f"Using cached result for step {step.id}")
                    context.step_results[step.id] = cached_result
                    self._store_step_outputs(step, cached_result, context)
                    context.log_step(step.id, "completed", "Step completed using cached result")
                    return
            
            # Execute the tool
            tool_result = await self._execute_tool(step.tool_name, step_inputs)
            
            # Store results
            context.step_results[step.id] = tool_result
            
            if tool_result.get("success", False):
                self._store_step_outputs(step, tool_result, context)
                context.log_step(step.id, "completed", f"Step completed successfully")
                
                # Cache result if enabled
                if self.cache and cache_key:
                    await self.cache.set(cache_key, tool_result, ttl=self.config.workflow.cache_expiry)
                    
            else:
                error_msg = tool_result.get("error", "Unknown error")
                context.log_step(step.id, "failed", f"Step failed: {error_msg}")
                raise RuntimeError(f"Step {step.id} failed: {error_msg}")
                
        except Exception as e:
            error_message = f"Error executing step {step.id}: {str(e)}"
            self.logger.error(error_message, exc_info=True)
            context.log_step(step.id, "error", error_message)
            
            context.step_results[step.id] = {
                "success": False,
                "error": error_message,
                "traceback": traceback.format_exc()
            }
            
            raise
    
    async def _prepare_step_inputs(self, step: WorkflowStep, context: ExecutionContext) -> Dict[str, Any]:
        """Prepare inputs for a step based on its requirements."""
        step_inputs = step.parameters.copy()
        
        # Resolve input references
        for input_key, input_value in step.parameters.items():
            if isinstance(input_value, str):
                # Check if this is a reference to previous step output
                if input_value in context.data_store:
                    step_inputs[input_key] = context.get_data(input_value)
                elif "." in input_value:  # Format like step_id.output_name
                    step_id, output_name = input_value.split(".", 1)
                    if step_id in context.step_results:
                        step_result = context.step_results[step_id]
                        if "data" in step_result and hasattr(step_result["data"], output_name):
                            step_inputs[input_key] = getattr(step_result["data"], output_name)
        
        return step_inputs
    
    async def _execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific tool with given parameters."""
        if tool_name in self.tool_implementations:
            tool = self.tool_implementations[tool_name]
            return await tool.execute(parameters)
        else:
            # Try to load tool dynamically
            try:
                # This would need to be implemented based on the tool registry
                return {"success": False, "error": f"Tool {tool_name} not implemented"}
            except Exception as e:
                return {"success": False, "error": f"Failed to execute {tool_name}: {str(e)}"}
    
    def _store_step_outputs(self, step: WorkflowStep, result: Dict[str, Any], context: ExecutionContext):
        """Store step outputs in the execution context."""
        if "data" in result:
            for output_name in step.outputs:
                if output_name in result:
                    context.store_data(output_name, result[output_name])
                else:
                    # Store the main data with the output name
                    context.store_data(output_name, result["data"])
    
    def _generate_cache_key(self, step: WorkflowStep, inputs: Dict[str, Any]) -> str:
        """Generate a cache key for a step execution."""
        # Create a deterministic key based on step and inputs
        key_data = {
            "tool_name": step.tool_name,
            "parameters": inputs
        }
        key_string = json.dumps(key_data, sort_keys=True, default=str)
        
        import hashlib
        return hashlib.md5(key_string.encode()).hexdigest()
    
    async def validate_workflow(self, workflow: Workflow) -> Dict[str, Any]:
        """
        Validate a workflow before execution.
        
        Args:
            workflow: The workflow to validate
            
        Returns:
            Validation results
        """
        validation_results = {
            "valid": True,
            "issues": [],
            "warnings": []
        }
        
        try:
            # Check workflow structure
            execution_order = workflow.get_execution_order()
            
            # Validate tools exist
            for step in execution_order:
                if step.tool_name not in self.tool_implementations:
                    validation_results["issues"].append(
                        f"Tool '{step.tool_name}' in step '{step.id}' is not implemented"
                    )
                    validation_results["valid"] = False
            
            # Check data flow
            available_data = set(["initial"])
            for step in execution_order:
                # Check if all inputs are available
                for input_ref in step.inputs:
                    if input_ref not in available_data:
                        validation_results["issues"].append(
                            f"Step '{step.id}' references unavailable input '{input_ref}'"
                        )
                        validation_results["valid"] = False
                
                # Add this step's outputs to available data
                available_data.update(step.outputs)
            
            # Check for unused outputs
            used_outputs = set()
            for step in execution_order:
                used_outputs.update(step.inputs)
            
            all_outputs = set()
            for step in execution_order:
                all_outputs.update(step.outputs)
            
            unused_outputs = all_outputs - used_outputs
            if unused_outputs:
                validation_results["warnings"].append(
                    f"Unused outputs: {unused_outputs}"
                )
            
        except Exception as e:
            validation_results["valid"] = False
            validation_results["issues"].append(f"Validation error: {str(e)}")
        
        return validation_results
    
    async def dry_run(self, workflow: Workflow) -> Dict[str, Any]:
        """
        Perform a dry run of the workflow without actually executing tools.
        
        Args:
            workflow: The workflow to dry run
            
        Returns:
            Dry run results
        """
        self.logger.info(f"Performing dry run of workflow: {workflow.metadata.name}")
        
        # First validate the workflow
        validation = await self.validate_workflow(workflow)
        if not validation["valid"]:
            return {
                "success": False,
                "error": "Workflow validation failed",
                "validation_issues": validation["issues"]
            }
        
        # Simulate execution
        execution_order = workflow.get_execution_order()
        simulated_results = []
        
        for step in execution_order:
            step_simulation = {
                "step_id": step.id,
                "tool_name": step.tool_name,
                "description": step.description,
                "inputs": step.inputs,
                "outputs": step.outputs,
                "parameters": step.parameters,
                "estimated_duration": self._estimate_step_duration(step),
                "resource_requirements": self._estimate_resource_requirements(step)
            }
            simulated_results.append(step_simulation)
        
        total_estimated_duration = sum(
            step["estimated_duration"] for step in simulated_results
        )
        
        return {
            "success": True,
            "workflow_id": workflow.metadata.id,
            "validation": validation,
            "execution_plan": simulated_results,
            "estimated_duration": total_estimated_duration,
            "resource_requirements": {
                "memory_mb": max(step["resource_requirements"]["memory_mb"] 
                               for step in simulated_results),
                "cpu_cores": max(step["resource_requirements"]["cpu_cores"] 
                               for step in simulated_results)
            }
        }
    
    def _estimate_step_duration(self, step: WorkflowStep) -> float:
        """Estimate duration for a step in seconds."""
        # Simple heuristic based on tool type
        duration_estimates = {
            "core_stack_watershed_data": 10.0,
            "google_places_search": 5.0,
            "spatial_intersection": 15.0,
            "distance_analysis": 20.0,
            "statistical_analysis": 5.0,
            "results_synthesizer": 10.0,
            "map_visualizer": 8.0
        }
        
        return duration_estimates.get(step.tool_name, 10.0)
    
    def _estimate_resource_requirements(self, step: WorkflowStep) -> Dict[str, Any]:
        """Estimate resource requirements for a step."""
        # Simple heuristic based on tool type
        resource_estimates = {
            "core_stack_watershed_data": {"memory_mb": 256, "cpu_cores": 1},
            "google_places_search": {"memory_mb": 128, "cpu_cores": 1},
            "spatial_intersection": {"memory_mb": 512, "cpu_cores": 2},
            "distance_analysis": {"memory_mb": 512, "cpu_cores": 2},
            "statistical_analysis": {"memory_mb": 256, "cpu_cores": 1},
            "results_synthesizer": {"memory_mb": 256, "cpu_cores": 1},
            "map_visualizer": {"memory_mb": 384, "cpu_cores": 1}
        }
        
        return resource_estimates.get(step.tool_name, {"memory_mb": 256, "cpu_cores": 1})