"""
PostgreSQL integration example for the Scientific Workflow Agent.

This example demonstrates how the agent uses PostgreSQL with PostGIS
for storing and analyzing spatial scientific data.
"""

import asyncio
import json
from datetime import datetime

from src.core.agent import ScientificWorkflowAgent
from src.core.config import AgentConfig


async def setup_database_example():
    """Example 1: Database Setup and Initialization"""
    print("\n" + "="*60)
    print("EXAMPLE 1: PostgreSQL Database Setup")
    print("="*60)
    
    try:
        # Initialize agent with PostgreSQL
        config = AgentConfig.from_env()
        agent = ScientificWorkflowAgent(config)
        
        print("🐘 Initializing PostgreSQL database with PostGIS...")
        await agent.initialize_database()
        print("✅ Database initialized successfully!")
        
        # Test database connection
        print("🧪 Testing database functionality...")
        
        # Get current statistics (should be empty initially)
        stats = await agent.get_tool_statistics()
        print(f"📊 Current tool usage stats: {len(stats.get('tool_usage', []))} tools tracked")
        
        # Get workflow history (should be empty initially)
        history = await agent.get_workflow_history()
        print(f"📜 Workflow history: {len(history)} executions found")
        
        return agent
        
    except Exception as e:
        print(f"❌ Database setup failed: {str(e)}")
        print("💡 Make sure PostgreSQL is running and properly configured")
        return None


async def spatial_data_example(agent):
    """Example 2: Spatial Data Storage and Retrieval"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Spatial Data with PostGIS")
    print("="*60)
    
    if not agent:
        print("⚠️  Skipping - agent not initialized")
        return
    
    try:
        # Run a spatial analysis workflow
        query = """
        Find micro-watersheds in Maharashtra and analyze their accessibility 
        to fertilizer shops. Store all spatial data in PostGIS for future analysis.
        """
        
        context = {
            "location": "Maharashtra, India",
            "analysis_type": "spatial_accessibility",
            "store_spatial_data": True
        }
        
        print(f"🗺️  Running spatial analysis workflow...")
        print(f"Query: {query}")
        
        result = await agent.analyze(query, context, return_workflow=True)
        
        if result["success"]:
            print("✅ Spatial analysis completed!")
            
            execution_id = result.get("database_id")
            if execution_id:
                print(f"💾 Data saved to database with ID: {execution_id}")
                
                # Retrieve spatial results from PostGIS
                print("🔍 Retrieving spatial data from PostGIS...")
                spatial_data = await agent.get_spatial_results(execution_id)
                
                print(f"📍 Retrieved {len(spatial_data)} spatial features")
                for i, feature in enumerate(spatial_data[:3]):  # Show first 3
                    print(f"  {i+1}. {feature['data_type']}: {feature['name']}")
                    if feature['geometry']:
                        geom_type = feature['geometry']['type']
                        print(f"     Geometry: {geom_type}")
            
            # Show insights
            insights = result["insights"]
            print(f"\n🎯 Key Insights:")
            for finding in insights.get("key_findings", [])[:2]:
                print(f"  • {finding}")
        else:
            print(f"❌ Analysis failed: {result.get('error')}")
    
    except Exception as e:
        print(f"❌ Spatial data example failed: {str(e)}")


async def workflow_tracking_example(agent):
    """Example 3: Workflow Tracking and Analytics"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Workflow Tracking and Analytics")
    print("="*60)
    
    if not agent:
        print("⚠️  Skipping - agent not initialized")
        return
    
    try:
        # Run multiple small workflows to generate data
        queries = [
            "Analyze rainfall patterns in Pune district",
            "Find forest degradation hotspots in Western Ghats",
            "Calculate water stress indicators for Karnataka"
        ]
        
        print("🔄 Running multiple workflows for analytics...")
        
        for i, query in enumerate(queries, 1):
            print(f"  {i}. {query[:50]}...")
            
            # Run quick analysis
            result = await agent.analyze(
                query, 
                {"location": f"India_region_{i}"},
                return_workflow=False
            )
            
            if result["success"]:
                print(f"     ✅ Completed")
            else:
                print(f"     ❌ Failed: {result.get('error', 'Unknown error')[:50]}")
        
        # Get updated statistics
        print("\n📊 Workflow Analytics:")
        
        # Tool usage statistics
        tool_stats = await agent.get_tool_statistics()
        if tool_stats.get('tool_usage'):
            print("  🔧 Most Used Tools:")
            for tool in tool_stats['tool_usage'][:5]:
                print(f"    • {tool['tool_name']}: {tool['usage_count']} uses "
                     f"({tool['success_rate']*100:.1f}% success)")
        
        # Workflow history
        history = await agent.get_workflow_history(limit=10)
        print(f"\n  📜 Recent Workflows ({len(history)} total):")
        for workflow in history[:3]:
            status_icon = "✅" if workflow['status'] == 'completed' else "❌"
            duration = workflow.get('duration_seconds', 0)
            print(f"    {status_icon} {workflow['query'][:50]}... "
                 f"({duration:.1f}s)")
    
    except Exception as e:
        print(f"❌ Workflow tracking example failed: {str(e)}")


async def database_queries_example(agent):
    """Example 4: Advanced Database Queries"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Advanced PostGIS Queries")
    print("="*60)
    
    if not agent:
        print("⚠️  Skipping - agent not initialized")
        return
    
    try:
        print("🔍 Demonstrating advanced PostGIS capabilities...")
        
        # This would typically be done through the database manager
        # For demo purposes, we'll show what's possible
        
        sample_queries = [
            "Spatial proximity analysis using ST_DWithin",
            "Buffer operations with ST_Buffer for catchment analysis",
            "Intersection analysis using ST_Intersects for land use",
            "Distance calculations with ST_Distance for accessibility",
            "Area calculations with ST_Area for watershed metrics"
        ]
        
        print("🗂️  PostGIS Spatial Operations Available:")
        for i, query_desc in enumerate(sample_queries, 1):
            print(f"  {i}. {query_desc}")
        
        # Show database schema information
        print(f"\n🏗️  Database Schema:")
        schema_info = {
            "workflow_executions": "Main workflow tracking table",
            "workflow_steps": "Individual step execution details", 
            "spatial_data": "PostGIS table for all spatial analysis results",
            "tool_usage": "Tool usage statistics and performance metrics"
        }
        
        for table, description in schema_info.items():
            print(f"  📊 {table}: {description}")
        
        print(f"\n🌍 PostGIS Extensions Enabled:")
        extensions = [
            "postgis: Core spatial functionality",
            "postgis_topology: Topological operations",
            "fuzzystrmatch: Fuzzy string matching",
            "postgis_tiger_geocoder: Address geocoding"
        ]
        
        for ext in extensions:
            print(f"  🔧 {ext}")
    
    except Exception as e:
        print(f"❌ Database queries example failed: {str(e)}")


async def data_persistence_example(agent):
    """Example 5: Data Persistence and Retrieval"""  
    print("\n" + "="*60)
    print("EXAMPLE 5: Data Persistence and Retrieval")
    print("="*60)
    
    if not agent:
        print("⚠️  Skipping - agent not initialized")
        return
    
    try:
        print("💾 Demonstrating data persistence capabilities...")
        
        # Run an analysis that generates significant data
        query = """
        Comprehensive analysis of agricultural sustainability in Tamil Nadu:
        1. Fetch rainfall and drought data
        2. Analyze soil quality indicators
        3. Map irrigation infrastructure
        4. Calculate sustainability scores by district
        5. Generate policy recommendations
        """
        
        context = {
            "location": "Tamil Nadu, India",
            "analysis_depth": "comprehensive",
            "include_recommendations": True,
            "store_all_intermediate_data": True
        }
        
        print("🔄 Running comprehensive analysis...")
        result = await agent.analyze(query, context, return_workflow=True)
        
        if result["success"]:
            execution_id = result.get("database_id")
            print(f"✅ Analysis completed and stored with ID: {execution_id}")
            
            # Demonstrate data retrieval capabilities
            print("\n🔍 Data Retrieval Capabilities:")
            
            # 1. Get workflow metadata
            history = await agent.get_workflow_history(limit=1)
            if history:
                latest = history[0]
                print(f"  📋 Latest workflow: {latest['query'][:50]}...")
                print(f"  ⏱️  Duration: {latest.get('duration_seconds', 0):.1f} seconds")
                print(f"  📅 Created: {latest['created_at']}")
            
            # 2. Get spatial data (if any)
            if execution_id:
                spatial_data = await agent.get_spatial_results(execution_id)
                print(f"  🗺️  Spatial features stored: {len(spatial_data)}")
            
            # 3. Show insights persistence
            insights = result.get("insights", {})
            findings_count = len(insights.get("key_findings", []))
            recs_count = len(insights.get("recommendations", []))
            print(f"  💡 Insights stored: {findings_count} findings, {recs_count} recommendations")
            
            print("\n🔄 This data is now available for:")
            capabilities = [
                "Future workflow inputs and context",
                "Comparative analysis across time periods", 
                "Meta-analysis of tool performance",
                "Building training datasets for ML models",
                "Generating progress reports and dashboards",
                "Supporting policy decision-making processes"
            ]
            
            for cap in capabilities:
                print(f"  • {cap}")
                
        else:
            print(f"❌ Analysis failed: {result.get('error')}")
    
    except Exception as e:
        print(f"❌ Data persistence example failed: {str(e)}")


async def main():
    """Run all PostgreSQL integration examples."""
    print("🐘 Scientific Workflow Agent - PostgreSQL Integration Examples")
    print("=" * 70)
    
    # Check if PostgreSQL is properly configured
    config = AgentConfig.from_env()
    if "postgresql" not in config.database.url:
        print("⚠️  Warning: Database URL doesn't appear to be PostgreSQL")
        print(f"   Current URL: {config.database.url}")
        print("   Please run ./setup_postgresql.sh first")
        return
    
    agent = None
    
    try:
        # Run examples
        agent = await setup_database_example()
        await spatial_data_example(agent)
        await workflow_tracking_example(agent)
        await database_queries_example(agent)
        await data_persistence_example(agent)
        
        print("\n" + "="*70)
        print("🎉 All PostgreSQL integration examples completed!")
        print("="*70)
        
        if agent:
            print("\n🏗️  Your PostgreSQL + PostGIS setup provides:")
            benefits = [
                "✅ Persistent storage of all workflow data and results",
                "✅ Advanced spatial analysis with PostGIS functions", 
                "✅ Efficient querying of large geospatial datasets",
                "✅ Concurrent access for multiple agent instances",
                "✅ ACID compliance for data integrity",
                "✅ Extensible schema for custom scientific domains",
                "✅ Built-in backup and recovery capabilities",
                "✅ Integration with GIS tools and visualization platforms"
            ]
            
            for benefit in benefits:
                print(f"  {benefit}")
                
            print(f"\n💡 Next Steps:")
            next_steps = [
                "Explore spatial queries in your PostgreSQL client",
                "Set up automated backups for your scientific data", 
                "Create custom PostGIS functions for domain-specific analysis",
                "Build dashboards connecting to your workflow database",
                "Scale to multiple agent instances with shared data"
            ]
            
            for step in next_steps:
                print(f"  • {step}")
    
    finally:
        # Cleanup
        if agent:
            await agent.close()


if __name__ == "__main__":
    asyncio.run(main())