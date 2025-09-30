"""
Main Scientific Workflow Agent implementation.

This is the core agent that orchestrates tools, builds workflows, and generates insights.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import json

from langchain.schema import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_community.callbacks.manager import get_openai_callback

from ..core.config import AgentConfig
from ..tools.registry import ToolRegistry
from ..knowledge.graph import KnowledgeGraph
from ..workflows.builder import WorkflowBuilder
from ..workflows.executor import WorkflowExecutor
from ..apis.core_stack import CoreStackAPI
from ..apis.external import ExternalAPIManager
from ..safety.validator import SafetyValidator
from ..database.manager import DatabaseManager
from ..utils.logging import setup_logging


class ScientificWorkflowAgent:
    """
    Main agent class that coordinates tool discovery, workflow building, and execution.
    
    The agent follows the SciToolAgent architecture with:
    1. Tool discovery and selection via knowledge graph
    2. Workflow planning and construction
    3. Safe execution with validation
    4. Result synthesis and insight generation
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize the Scientific Workflow Agent."""
        self.config = config or AgentConfig.from_env()
        self.logger = setup_logging(self.config.log_level, self.config.log_file)
        
        # Initialize core components
        self.tool_registry = ToolRegistry()
        self.knowledge_graph = KnowledgeGraph()
        self.workflow_builder = WorkflowBuilder(self.tool_registry, self.knowledge_graph)
        self.workflow_executor = WorkflowExecutor(self.config)
        
        # Initialize API managers
        self.core_stack_api = CoreStackAPI(self.config.apis)
        self.external_apis = ExternalAPIManager(self.config.apis)
        
        # Initialize database
        self.database = DatabaseManager(self.config)
        
        # Initialize safety and validation
        self.safety_validator = SafetyValidator(self.config)
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # State tracking
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.conversation_history: List[BaseMessage] = []
        
        self.logger.info(f"ScientificWorkflowAgent initialized with session {self.session_id}")
    
    def _initialize_llm(self):
        """Initialize the language model based on configuration."""
        if self.config.llm.provider == "openai":
            return ChatOpenAI(
                model=self.config.llm.model,
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens,
                request_timeout=self.config.llm.timeout,
            )
        elif self.config.llm.provider == "anthropic":
            return ChatAnthropic(
                model=self.config.llm.model,
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens,
                timeout=self.config.llm.timeout,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.llm.provider}")
    
    async def analyze(self, 
                     query: str, 
                     context: Optional[Dict[str, Any]] = None,
                     return_workflow: bool = False) -> Dict[str, Any]:
        """
        Main analysis method that processes a scientific query and returns insights.
        
        Args:
            query: Natural language description of the analysis needed
            context: Optional context information (location, time range, etc.)
            return_workflow: Whether to return the constructed workflow
            
        Returns:
            Dictionary containing results, insights, and optionally the workflow
        """
        self.logger.info(f"Starting analysis for query: {query}")
        
        try:
            # Step 1: Parse and understand the query
            parsed_query = await self._parse_query(query, context)
            
            # Step 2: Discover relevant tools and data sources
            relevant_tools = await self._discover_tools(parsed_query)
            
            # Step 3: Build the workflow
            workflow = await self._build_workflow(parsed_query, relevant_tools)
            
            # Step 4: Validate workflow safety
            if self.config.workflow.enable_safety_checks:
                safety_result = await self.safety_validator.validate_workflow(workflow)
                if not safety_result.is_safe:
                    raise ValueError(f"Workflow failed safety validation: {safety_result.issues}")
            
            # Step 5: Execute the workflow
            execution_result = await self.workflow_executor.execute(workflow)
            
            # Step 6: Generate insights and synthesis
            insights = await self._generate_insights(execution_result, parsed_query)
            
            # Prepare response
            result = {
                "session_id": self.session_id,
                "query": query,
                "insights": insights,
                "execution_result": execution_result,
                "timestamp": datetime.now().isoformat(),
                "success": True
            }
            
            if return_workflow:
                result["workflow"] = workflow.to_dict()
            
            # Save to database
            try:
                execution_id = await self.database.save_workflow_execution({
                    "workflow_id": workflow.metadata.id,
                    "session_id": self.session_id,
                    "query": query,
                    "context": context,
                    "status": "completed",
                    "duration_seconds": execution_result.get("summary", {}).get("duration_seconds"),
                    "results": execution_result,
                    "insights": insights
                })
                
                # Save workflow steps
                if "step_results" in execution_result:
                    steps_data = []
                    for step_id, step_result in execution_result["step_results"].items():
                        steps_data.append({
                            "step_id": step_id,
                            "tool_name": step_result.get("tool_name", "unknown"),
                            "status": "completed" if step_result.get("success") else "failed",
                            "results": step_result,
                            "error": step_result.get("error")
                        })
                    
                    await self.database.save_workflow_steps(execution_id, steps_data)
                
                result["database_id"] = execution_id
                
            except Exception as db_error:
                self.logger.warning(f"Failed to save to database: {str(db_error)}")
            
            self.logger.info("Analysis completed successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Analysis failed: {str(e)}", exc_info=True)
            return {
                "session_id": self.session_id,
                "query": query,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "success": False
            }
    
    async def _parse_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Parse the natural language query to extract intent and parameters."""
        system_prompt = f"""
        You are a scientific workflow agent. Parse the following query to extract:
        1. Primary intent (analysis type, research question)
        2. Data requirements (spatial, temporal, thematic)
        3. Expected outputs and visualizations
        4. Geographic scope and constraints
        5. Relevant scientific domains
        
        Return your analysis as JSON with these keys:
        - intent: Main research objective
        - data_sources: List of required data types
        - spatial_scope: Geographic constraints
        - temporal_scope: Time range if specified
        - output_types: Expected result formats
        - domains: Scientific domains involved
        - parameters: Specific parameters or thresholds
        
        Query: {query}
        Context: {json.dumps(context or {}, indent=2)}
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ]
        
        response = await self.llm.agenerate([messages])
        parsed_content = response.generations[0][0].text
        
        try:
            parsed_query = json.loads(parsed_content)
        except json.JSONDecodeError:
            # Fallback to basic parsing
            parsed_query = {
                "intent": query,
                "data_sources": [],
                "spatial_scope": context.get("location") if context else None,
                "temporal_scope": context.get("time_range") if context else None,
                "output_types": ["analysis", "visualization"],
                "domains": ["environmental", "geospatial"],
                "parameters": {}
            }
        
        return parsed_query
    
    async def _discover_tools(self, parsed_query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover relevant tools using the knowledge graph."""
        domains = parsed_query.get("domains", [])
        data_sources = parsed_query.get("data_sources", [])
        
        # Query knowledge graph for relevant tools
        relevant_tools = self.knowledge_graph.find_tools(
            domains=domains,
            data_types=data_sources,
            capabilities=parsed_query.get("output_types", [])
        )
        
        # Rank tools by relevance
        ranked_tools = self.knowledge_graph.rank_tools(relevant_tools, parsed_query)
        
        return ranked_tools[:10]  # Top 10 most relevant tools
    
    async def _build_workflow(self, parsed_query: Dict[str, Any], tools: List[Dict[str, Any]]) -> Any:
        """Build the workflow using the workflow builder."""
        return await self.workflow_builder.build_workflow(
            query=parsed_query,
            available_tools=tools,
            apis={
                "core_stack": self.core_stack_api,
                "external": self.external_apis
            }
        )
    
    async def _generate_insights(self, execution_result: Dict[str, Any], parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights and synthesis from execution results."""
        system_prompt = f"""
        You are a scientific insight generator. Analyze the workflow execution results 
        and generate meaningful insights that answer the original research question.
        
        Focus on:
        1. Key findings and patterns
        2. Scientific significance
        3. Policy or management implications
        4. Limitations and uncertainties
        5. Recommendations for action
        6. Suggestions for further research
        
        Original Query Intent: {parsed_query.get('intent', 'Not specified')}
        
        Provide insights as JSON with these keys:
        - key_findings: List of main discoveries
        - significance: Scientific importance
        - implications: Practical applications
        - limitations: Known constraints or uncertainties  
        - recommendations: Actionable suggestions
        - further_research: Ideas for additional studies
        - summary: Executive summary paragraph
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Execution Results: {json.dumps(execution_result, indent=2)}")
        ]
        
        response = await self.llm.agenerate([messages])
        insights_content = response.generations[0][0].text
        
        try:
            insights = json.loads(insights_content)
        except json.JSONDecodeError:
            insights = {
                "key_findings": ["Analysis completed successfully"],
                "significance": "Results provide valuable scientific insights",
                "implications": "Findings may inform decision-making",
                "limitations": "Results should be interpreted with appropriate context",
                "recommendations": ["Review results carefully", "Consider additional validation"],
                "further_research": ["Explore related questions", "Validate with additional data"],
                "summary": insights_content
            }
        
        return insights
    
    def build_stacd_dag(self, query: str, base_dag: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Build or modify a STACD DAG based on the query.
        
        Args:
            query: Description of desired DAG modifications
            base_dag: Optional existing DAG to modify
            
        Returns:
            New or modified STACD DAG specification
        """
        return self.workflow_builder.build_stacd_dag(query, base_dag)
    
    def get_available_tools(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get list of available tools, optionally filtered by domain."""
        return self.tool_registry.list_tools(domain=domain)
    
    def get_session_history(self) -> List[Dict[str, Any]]:
        """Get the conversation history for this session."""
        return [
            {
                "type": msg.__class__.__name__,
                "content": msg.content,
                "timestamp": getattr(msg, "timestamp", None)
            }
            for msg in self.conversation_history
        ]
    
    async def get_workflow_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get workflow execution history from database."""
        try:
            return await self.database.get_workflow_history(
                session_id=self.session_id,
                limit=limit
            )
        except Exception as e:
            self.logger.error(f"Error getting workflow history: {str(e)}")
            return []
    
    async def get_spatial_results(self, execution_id: str) -> List[Dict[str, Any]]:
        """Get spatial analysis results for a specific execution."""
        try:
            return await self.database.get_spatial_analysis_results(execution_id)
        except Exception as e:
            self.logger.error(f"Error getting spatial results: {str(e)}")
            return []
    
    async def get_tool_statistics(self) -> Dict[str, Any]:
        """Get tool usage statistics from database."""
        try:
            return await self.database.get_tool_usage_statistics()
        except Exception as e:
            self.logger.error(f"Error getting tool statistics: {str(e)}")
            return {}
    
    async def initialize_database(self):
        """Initialize the database schema."""
        try:
            await self.database.initialize_database()
            self.logger.info("Database initialized successfully")
        except Exception as e:
            self.logger.error(f"Database initialization failed: {str(e)}")
            raise
    
    async def cleanup_old_data(self, days_old: int = 30):
        """Clean up old workflow data from database."""
        try:
            await self.database.cleanup_old_data(days_old)
            self.logger.info(f"Cleaned up data older than {days_old} days")
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {str(e)}")
    
    async def close(self):
        """Close database connections and cleanup resources."""
        try:
            await self.database.close()
            self.logger.info("Agent cleanup completed")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")