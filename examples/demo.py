"""
Example script demonstrating the Scientific Workflow Agent.

This script shows how to use the agent to build and execute scientific workflows
that combine CoRE stack data with external APIs for novel insights.
"""

import asyncio
import json
from datetime import datetime

from src.core.agent import ScientificWorkflowAgent
from src.core.config import AgentConfig


async def example_fertilizer_accessibility():
    """
    Example 1: Fertilizer Accessibility Analysis
    
    This example demonstrates intersecting micro-watersheds with fertilizer shop
    locations to rank watersheds by accessibility to agricultural inputs.
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Fertilizer Accessibility Analysis")
    print("="*60)
    
    # Initialize the agent
    config = AgentConfig.from_env()
    agent = ScientificWorkflowAgent(config)
    
    # Define the research query
    query = """
    Analyze the accessibility of fertilizer shops for micro-watersheds in Pune tehsil.
    Intersect micro-watershed boundaries with locations of fertilizer shops within 10km radius.
    Rank watersheds based on their proximity to fertilizer shops and calculate accessibility scores.
    """
    
    context = {
        "location": "Pune, Maharashtra",
        "time_range": {"start": "2023-01-01", "end": "2023-12-31"},
        "max_distance": 10000  # 10km in meters
    }
    
    print(f"Query: {query}")
    print(f"Context: {json.dumps(context, indent=2)}")
    
    try:
        # Execute the analysis
        result = await agent.analyze(
            query=query, 
            context=context,
            return_workflow=True
        )
        
        if result["success"]:
            print("\n✅ Analysis completed successfully!")
            
            # Display insights
            insights = result["insights"]
            print(f"\n📊 Key Findings:")
            for finding in insights.get("key_findings", [])[:3]:
                print(f"  • {finding}")
            
            print(f"\n🎯 Recommendations:")
            for rec in insights.get("recommendations", [])[:3]:
                print(f"  • {rec}")
            
            # Display workflow information
            if "workflow" in result:
                workflow = result["workflow"]
                print(f"\n🔧 Workflow executed with {len(workflow['steps'])} steps")
                print(f"   Duration: {result['execution_result']['summary']['duration_seconds']:.2f} seconds")
        else:
            print(f"❌ Analysis failed: {result['error']}")
    
    except Exception as e:
        print(f"❌ Error running example: {str(e)}")


async def example_forest_restoration():
    """
    Example 2: Forest Restoration Planning
    
    This example shows combining forest degradation data with native species
    databases to recommend suitable tree species for restoration.
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Forest Restoration Planning")
    print("="*60)
    
    # Initialize the agent
    config = AgentConfig.from_env()
    agent = ScientificWorkflowAgent(config)
    
    # Define the research query
    query = """
    Identify areas with high forest degradation in Western Ghats region and recommend
    native tree species suitable for restoration. Combine forest loss data with 
    EcoregionsTreeFinder database to match species to local ecological conditions.
    Priority areas should have recent forest loss but suitable restoration potential.
    """
    
    context = {
        "location": "Western Ghats, Maharashtra",
        "ecoregion": "Western_Ghats_montane_rain_forests",
        "time_range": {"start": "2020-01-01", "end": "2023-12-31"},
        "restoration_priority": "high"
    }
    
    print(f"Query: {query}")
    print(f"Context: {json.dumps(context, indent=2)}")
    
    try:
        # Execute the analysis
        result = await agent.analyze(
            query=query, 
            context=context,
            return_workflow=True
        )
        
        if result["success"]:
            print("\n✅ Analysis completed successfully!")
            
            # Display insights
            insights = result["insights"]
            print(f"\n🌲 Restoration Insights:")
            for finding in insights.get("key_findings", [])[:3]:
                print(f"  • {finding}")
            
            print(f"\n🌱 Recommended Actions:")
            for rec in insights.get("recommendations", [])[:3]:
                print(f"  • {rec}")
            
            # Display summary
            summary = insights.get("summary", "Restoration analysis completed")
            print(f"\n📋 Summary: {summary}")
        else:
            print(f"❌ Analysis failed: {result['error']}")
    
    except Exception as e:
        print(f"❌ Error running example: {str(e)}")


async def example_stacd_dag_creation():
    """
    Example 3: STACD DAG Creation
    
    This example demonstrates creating a new STACD DAG for automated analysis.
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: STACD DAG Creation")
    print("="*60)
    
    # Initialize the agent
    config = AgentConfig.from_env()
    agent = ScientificWorkflowAgent(config)
    
    # Define DAG requirements
    dag_query = """
    Create a STACD DAG for monthly agricultural risk assessment that:
    1. Fetches rainfall and drought data from CoRE stack
    2. Analyzes cropping intensity changes
    3. Calculates risk scores for each micro-watershed
    4. Generates alerts for high-risk areas
    5. Creates visualization dashboard
    """
    
    print(f"DAG Query: {dag_query}")
    
    try:
        # Build the STACD DAG
        dag_spec = agent.build_stacd_dag(dag_query)
        
        print("\n✅ STACD DAG created successfully!")
        print(f"DAG ID: {dag_spec['dag_id']}")
        print(f"Description: {dag_spec['description']}")
        print(f"Number of tasks: {len(dag_spec['tasks'])}")
        
        print(f"\n📋 Task Structure:")
        for i, task in enumerate(dag_spec['tasks'][:5]):  # Show first 5 tasks
            print(f"  {i+1}. {task['task_id']}: {task['description']}")
        
        # Save DAG specification
        dag_filename = f"dag_{dag_spec['dag_id']}.json"
        with open(dag_filename, 'w') as f:
            json.dump(dag_spec, f, indent=2)
        print(f"\n💾 DAG specification saved to: {dag_filename}")
    
    except Exception as e:
        print(f"❌ Error creating DAG: {str(e)}")


async def example_workflow_improvement():
    """
    Example 4: Workflow Improvement Suggestions
    
    This example shows how the agent can suggest improvements to existing workflows.
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Workflow Improvement Suggestions")
    print("="*60)
    
    # Initialize the agent
    config = AgentConfig.from_env()
    agent = ScientificWorkflowAgent(config)
    
    # First create a simple workflow
    query = "Analyze rainfall patterns for agricultural planning"
    context = {"location": "Maharashtra"}
    
    try:
        # Create initial workflow
        result = await agent.analyze(query, context, return_workflow=True)
        
        if result["success"] and "workflow" in result:
            print("✅ Initial workflow created")
            
            # Get available tools and knowledge for suggestions
            available_tools = agent.get_available_tools()
            print(f"📊 Available tools: {len(available_tools)}")
            
            # This would use the knowledge graph to suggest improvements
            # For demo purposes, we'll show some example suggestions
            suggestions = [
                {
                    "type": "tool_addition",
                    "description": "Add weather forecasting data for better predictions",
                    "priority": "medium"
                },
                {
                    "type": "data_validation",
                    "description": "Include data quality checks before analysis",
                    "priority": "high"
                },
                {
                    "type": "visualization",
                    "description": "Add interactive maps for better data exploration",
                    "priority": "low"
                }
            ]
            
            print(f"\n💡 Workflow Improvement Suggestions:")
            for suggestion in suggestions:
                priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                emoji = priority_emoji.get(suggestion["priority"], "🔵")
                print(f"  {emoji} {suggestion['description']} (Priority: {suggestion['priority']})")
        else:
            print(f"❌ Failed to create initial workflow: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        print(f"❌ Error in workflow improvement example: {str(e)}")


async def main():
    """Run all examples."""
    print("🚀 Scientific Workflow Agent - Example Demonstrations")
    print("=" * 60)
    
    # Check configuration
    config = AgentConfig.from_env()
    api_status = config.validate_api_keys()
    
    print("🔧 Configuration Status:")
    for service, available in api_status.items():
        status = "✅" if available else "❌"
        print(f"  {status} {service.replace('_', ' ').title()}")
    
    if not any(api_status.values()):
        print("\n⚠️  Warning: No API keys configured. Examples will run in demo mode.")
        print("   Set API keys in .env file for full functionality.")
    
    # Run examples
    await example_fertilizer_accessibility()
    await example_forest_restoration()  
    await example_stacd_dag_creation()
    await example_workflow_improvement()
    
    print("\n" + "="*60)
    print("🎉 All examples completed!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())