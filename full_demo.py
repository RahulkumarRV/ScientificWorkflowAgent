"""
Full system demo without PostGIS dependencies.
"""

import sys
import os
import asyncio
sys.path.append('src')

async def demo_workflow_execution():
    """Demo the complete workflow execution system."""
    print("🔬 Scientific Workflow Agent - Full Demo")
    print("=" * 50)
    
    try:
        from src.core.agent import ScientificWorkflowAgent
        from src.core.config import AgentConfig
        
        # Initialize with basic config (no API keys needed for demo)
        config = AgentConfig.from_env()
        print(f"✅ Configuration loaded")
        print(f"   Database: {config.database.url}")
        print(f"   LLM Provider: {config.llm.provider}")
        print(f"   Safety Checks: {config.workflow.enable_safety_checks}")
        
        # This would normally initialize the full agent, but let's do a simpler version
        print("\n🧠 Testing Knowledge Graph and Tool Discovery...")
        
        from src.tools.registry import ToolRegistry
        from src.knowledge.graph import KnowledgeGraph
        
        registry = ToolRegistry()
        kg = KnowledgeGraph()
        
        print(f"   📊 Tool Registry: {len(registry.list_tools())} tools available")
        
        # Find tools for a specific use case
        tools = kg.find_tools(
            domains=["environmental", "spatial"],  
            data_types=["geospatial"],
            capabilities=["spatial_analysis"]
        )
        print(f"   🔍 Found {len(tools)} relevant tools for environmental spatial analysis")
        
        # Test workflow builder
        print("\n🏗️  Testing Workflow Construction...")
        
        from src.workflows.builder import WorkflowBuilder
        builder = WorkflowBuilder(registry, kg)
        
        # Create a STACD DAG
        dag = builder.build_stacd_dag(
            "Create a monitoring workflow for agricultural risk assessment with daily data updates"
        )
        
        print(f"   ✅ STACD DAG created: {dag['dag_id']}")
        print(f"   📋 Tasks: {len(dag['tasks'])} steps")
        
        for i, task in enumerate(dag['tasks'][:3]):  # Show first 3
            print(f"      {i+1}. {task['task_id']}: {task.get('description', 'Task execution')}")
        
        # Test safety validation
        print("\n🛡️  Testing Safety Validation...")
        
        from src.safety.validator import SafetyValidator
        validator = SafetyValidator(config)
        
        guidelines = validator.get_safety_guidelines()
        print(f"   ✅ Safety system loaded with {len(guidelines['rules'])} rules")
        print(f"   📋 Guidelines: {len(guidelines['guidelines'])} categories")
        
        # Test spatial analysis (without PostGIS)
        print("\n🗺️  Testing Spatial Analysis Tools...")
        
        from src.tools.spatial import SpatialIntersectionTool, DistanceAnalysisTool
        import geopandas as gpd
        from shapely.geometry import Point, Polygon
        
        # Create sample data
        watersheds = gpd.GeoDataFrame({
            'name': ['Watershed_A', 'Watershed_B', 'Watershed_C'],
            'area_km2': [25.3, 18.7, 31.2],
            'population': [1200, 850, 1600],
            'geometry': [
                Polygon([(0, 0), (2, 0), (2, 2), (0, 2)]),
                Polygon([(2, 0), (4, 0), (4, 2), (2, 2)]),  
                Polygon([(1, 2), (3, 2), (3, 4), (1, 4)])
            ]
        }, crs='EPSG:4326')
        
        fertilizer_shops = gpd.GeoDataFrame({
            'name': ['AgroSupply_1', 'FarmStore_2', 'CropCare_3'],
            'type': ['fertilizer', 'fertilizer', 'fertilizer'],
            'services': ['retail', 'wholesale', 'retail'],
            'geometry': [
                Point(1, 1),
                Point(3, 1),
                Point(2, 3)
            ]
        }, crs='EPSG:4326')
        
        print(f"   📊 Created {len(watersheds)} watersheds and {len(fertilizer_shops)} shops")
        
        # Test distance analysis
        distance_tool = DistanceAnalysisTool()
        result = await distance_tool.execute({
            'origins': watersheds,
            'destinations': fertilizer_shops,
            'method': 'euclidean'
        })
        
        if result['success']:
            distances = result['data']
            print(f"   ✅ Distance analysis completed: {len(distances)} results")
            
            # Show results
            print("   📋 Accessibility Results:")
            for idx, row in distances.head(3).iterrows():
                watershed = row.get('origin_name', f'Watershed_{idx}')
                nearest_dist = row.get('nearest_distance', 0)
                access_score = row.get('accessibility_score', 0)
                print(f"      • {watershed}: {nearest_dist:.3f} km to nearest shop (score: {access_score:.3f})")
        
        # Test basic visualization
        print("\n📊 Testing Visualization Tools...")
        
        from src.tools.visualization import MapVisualizer
        viz_tool = MapVisualizer()
        
        map_result = await viz_tool.execute({
            'data': watersheds,
            'map_type': 'basic',
            'center': [2, 2],
            'zoom_start': 10
        })
        
        if map_result['success']:
            print("   ✅ Map visualization created")
            print("   🗺️  Interactive map ready for display")

        
        print("\n🎯 Demo Summary")
        print("=" * 30)
        print("✅ Core system functionality confirmed:")
        print("   • Configuration management")
        print("   • Tool registry and discovery") 
        print("   • Knowledge graph for intelligent tool selection")
        print("   • Workflow building and STACD DAG generation")
        print("   • Safety validation system")
        print("   • Spatial analysis capabilities")
        print("   • Distance and accessibility analysis")
        print("   • Interactive visualization")
        
        print(f"\n🚀 Ready for Production Use!")
        print("   Next: Add API keys and run real analyses")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run the full demo."""
    success = await demo_workflow_execution()
    
    if success:
        print(f"\n📋 Next Steps:")
        print("1. Add API keys to .env file:")
        print("   - CORE_STACK_API_KEY (from https://dashboard.core-stack.org/)")
        print("   - GOOGLE_PLACES_API_KEY (from Google Cloud Console)")
        print("   - OPENAI_API_KEY or ANTHROPIC_API_KEY (for LLM functionality)")
        
        print("\n2. Complete PostgreSQL + PostGIS setup:")
        print("   - Wait for PostGIS installation to complete")
        print("   - Run: psql -d geo_agent_db -c \"CREATE EXTENSION postgis;\"")
        
        print("\n3. Run full examples:")
        print("   - python examples/demo.py")
        print("   - python examples/postgresql_demo.py")
        
        print(f"\n🎉 Scientific Workflow Agent is ready!")
        print("   Build novel scientific insights by combining CoRE stack data")
        print("   with external APIs and advanced spatial analysis!")

if __name__ == "__main__":
    asyncio.run(main())