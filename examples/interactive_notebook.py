"""
Jupyter notebook example for interactive workflow development.

This notebook demonstrates how to use the Scientific Workflow Agent
interactively for exploratory analysis and workflow development.
"""

# Cell 1: Setup and Imports
import asyncio
import sys
import os

# Add src to path
sys.path.append('../src')

from src.core.agent import ScientificWorkflowAgent
from src.core.config import AgentConfig
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import folium

print("🔬 Scientific Workflow Agent - Interactive Development")

# Cell 2: Initialize Agent
# Load configuration
config = AgentConfig.from_env()

# Check API availability
api_status = config.validate_api_keys()
print("API Status:")
for service, available in api_status.items():
    status = "✅" if available else "❌"
    print(f"  {status} {service}")

# Initialize agent
agent = ScientificWorkflowAgent(config)
print(f"\n🤖 Agent initialized with session: {agent.session_id}")

# Cell 3: Explore Available Tools
# Get available tools
tools = agent.get_available_tools()
print(f"📊 Available Tools: {len(tools)}")

# Display tools by category
tool_df = pd.DataFrame(tools)
if not tool_df.empty:
    print("\nTools by Type:")
    print(tool_df.groupby('tool_type').size())
    
    print("\nTools by Domain:")
    domains = []
    for tool in tools:
        domains.extend(tool.get('domains', []))
    domain_counts = pd.Series(domains).value_counts()
    print(domain_counts.head())

# Cell 4: Interactive Query Analysis
# Define research question
research_question = """
Find micro-watersheds in Maharashtra with high water stress and analyze their
accessibility to water infrastructure. Combine rainfall deficit data with
distances to water sources and irrigation facilities.
"""

print(f"🔍 Research Question:")
print(research_question)

# Prepare context
context = {
    "location": "Maharashtra, India",
    "time_range": {"start": "2022-01-01", "end": "2023-12-31"},
    "water_stress_threshold": 0.7,
    "max_distance_km": 5
}

print(f"\n📍 Context: {context}")

# Cell 5: Execute Analysis
# Run the analysis
async def run_analysis():
    result = await agent.analyze(
        query=research_question,
        context=context,
        return_workflow=True
    )
    return result

# Execute in Jupyter
result = await run_analysis()

if result["success"]:
    print("✅ Analysis completed successfully!")
    
    # Display execution summary
    summary = result["execution_result"]["summary"]
    print(f"\n📈 Execution Summary:")
    print(f"  Duration: {summary['duration_seconds']:.2f} seconds")
    print(f"  Steps: {summary['total_steps']}")
    print(f"  Success Rate: {summary['successful_steps']}/{summary['total_steps']}")
    
    # Display insights
    insights = result["insights"]
    print(f"\n🎯 Key Insights:")
    for finding in insights.get("key_findings", []):
        print(f"  • {finding}")
else:
    print(f"❌ Analysis failed: {result['error']}")

# Cell 6: Workflow Visualization
if result["success"] and "workflow" in result:
    workflow = result["workflow"]
    
    # Create workflow diagram (simplified)
    import networkx as nx
    
    G = nx.DiGraph()
    
    # Add nodes and edges
    for step in workflow["steps"]:
        G.add_node(step["id"], 
                  tool=step["tool_name"],
                  description=step["description"][:50] + "...")
        
        for input_id in step["inputs"]:
            if input_id != "initial":
                G.add_edge(input_id, step["id"])
    
    # Draw workflow graph
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, k=2)
    
    nx.draw(G, pos, 
            with_labels=True,
            node_color='lightblue',
            node_size=3000,
            font_size=8,
            arrows=True,
            arrowsize=20)
    
    plt.title("Workflow Execution Graph")
    plt.tight_layout()
    plt.show()

# Cell 7: Data Exploration
# If we have actual data results, explore them
if result["success"]:
    data_outputs = result["execution_result"]["data"]
    
    print("📊 Available Data Outputs:")
    for key, data in data_outputs.items():
        if hasattr(data, 'shape'):
            print(f"  {key}: {type(data).__name__} with shape {data.shape}")
        else:
            print(f"  {key}: {type(data).__name__}")
    
    # Create sample visualizations
    # This would be customized based on actual data structure
    print("\n🗺️  Creating sample visualization...")
    
    # Create a sample map (placeholder)
    sample_map = folium.Map(location=[19.0760, 72.8777], zoom_start=7)
    folium.Marker(
        location=[19.0760, 72.8777],
        popup="Sample Analysis Location",
        tooltip="Maharashtra, India"
    ).add_to(sample_map)
    
    # Save map
    sample_map.save("analysis_map.html")
    print("Map saved as 'analysis_map.html'")

# Cell 8: Workflow Customization
# Create a custom STACD DAG
dag_query = """
Create a daily monitoring DAG that:
1. Fetches latest rainfall data
2. Calculates water stress indicators  
3. Identifies at-risk watersheds
4. Sends alerts if thresholds exceeded
5. Updates monitoring dashboard
"""

print("🏗️  Creating Custom STACD DAG...")
custom_dag = agent.build_stacd_dag(dag_query)

print(f"DAG Created: {custom_dag['dag_id']}")
print(f"Tasks: {len(custom_dag['tasks'])}")

# Display task structure
for i, task in enumerate(custom_dag['tasks']):
    print(f"  {i+1}. {task['task_id']}")

# Cell 9: Performance Analysis
# Analyze workflow performance
if result["success"]:
    execution_log = result["execution_result"]["execution_log"]
    
    # Create performance dataframe
    perf_data = []
    for log_entry in execution_log:
        if log_entry["status"] == "completed":
            perf_data.append({
                "step": log_entry["step_id"],
                "timestamp": log_entry["timestamp"],
                "status": log_entry["status"]
            })
    
    if perf_data:
        perf_df = pd.DataFrame(perf_data)
        print("⚡ Performance Analysis:")
        print(f"  Total steps completed: {len(perf_df)}")
        print(f"  Average step completion: {len(perf_df)/len(workflow['steps'])*100:.1f}%")

# Cell 10: Export and Save
# Save results and workflow for later use
import json
from datetime import datetime

# Prepare export data
export_data = {
    "session_id": agent.session_id,
    "timestamp": datetime.now().isoformat(),
    "query": research_question,
    "context": context,
    "result": result,
    "workflow": result.get("workflow") if result["success"] else None
}

# Save to file
export_filename = f"analysis_results_{agent.session_id}.json"
with open(export_filename, 'w') as f:
    json.dump(export_data, f, indent=2, default=str)

print(f"💾 Results exported to: {export_filename}")

print("\n🎉 Interactive analysis complete!")
print("You can now:")
print("  • Modify the research question and re-run")
print("  • Explore different contexts and parameters")
print("  • Create custom workflows and DAGs")
print("  • Export results for further analysis")