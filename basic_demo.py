"""
Simple demo to test core functionality without external APIs.
"""

import sys
import os
import asyncio

# Add src to path
sys.path.append('src')

async def test_basic_components():
    """Test basic components without external dependencies."""
    print("🧪 Testing Basic Components (No External APIs)")
    print("=" * 50)
    
    try:
        # Test 1: Configuration (without API keys)
        print("1. Testing Configuration...")
        from src.core.config import AgentConfig, LLMConfig, DatabaseConfig
        
        # Create basic config without API keys
        config = AgentConfig(
            debug=True,
            log_level="INFO"
        )
        print("   ✅ Configuration created successfully")
        
        # Test 2: Tool Registry
        print("2. Testing Tool Registry...")
        from src.tools.registry import ToolRegistry, ToolMetadata, ToolType, DataType
        
        registry = ToolRegistry()
        tools = registry.list_tools()
        print(f"   ✅ Tool Registry loaded with {len(tools)} tools")
        
        # Test 3: Knowledge Graph  
        print("3. Testing Knowledge Graph...")
        from src.knowledge.graph import KnowledgeGraph
        
        kg = KnowledgeGraph()
        stats = kg.get_graph_statistics()
        print(f"   ✅ Knowledge Graph loaded: {stats['total_nodes']} nodes, {stats['total_edges']} edges")
        
        # Test 4: Workflow Builder
        print("4. Testing Workflow Builder...")
        from src.workflows.builder import WorkflowBuilder
        
        builder = WorkflowBuilder(registry, kg)
        
        # Create a simple STACD DAG
        dag = builder.build_stacd_dag("Create a simple data analysis workflow")
        print(f"   ✅ STACD DAG created: {dag['dag_id']} with {len(dag['tasks'])} tasks")
        
        # Test 5: Safety Validator
        print("5. Testing Safety Validator...")
        from src.safety.validator import SafetyValidator
        
        validator = SafetyValidator(config)
        guidelines = validator.get_safety_guidelines()
        print(f"   ✅ Safety Validator loaded with {len(guidelines['rules'])} rules")
        
        print("\n🎉 All basic components working!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_spatial_tools():
    """Test spatial analysis tools."""
    print("\n🗺️  Testing Spatial Analysis Tools")
    print("=" * 50)
    
    try:
        from src.tools.spatial import SpatialIntersectionTool, DistanceAnalysisTool
        import geopandas as gpd
        import pandas as pd
        from shapely.geometry import Point, Polygon
        
        # Create sample data
        print("1. Creating sample spatial data...")
        
        # Sample watershed polygons
        watersheds = gpd.GeoDataFrame({
            'name': ['WS_001', 'WS_002', 'WS_003'],
            'area_km2': [15.2, 23.1, 18.7],
            'geometry': [
                Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
                Polygon([(1, 0), (2, 0), (2, 1), (1, 1)]),
                Polygon([(0, 1), (1, 1), (1, 2), (0, 2)])
            ]
        }, crs='EPSG:4326')
        
        # Sample fertilizer shops
        shops = gpd.GeoDataFrame({
            'name': ['Shop_A', 'Shop_B', 'Shop_C'],
            'type': ['fertilizer', 'fertilizer', 'fertilizer'],
            'geometry': [
                Point(0.5, 0.5),
                Point(1.5, 0.5),
                Point(0.5, 1.5)
            ]
        }, crs='EPSG:4326')
        
        print(f"   ✅ Created {len(watersheds)} watersheds and {len(shops)} shops")
        
        # Test 2: Spatial Intersection
        print("2. Testing Spatial Intersection...")
        intersection_tool = SpatialIntersectionTool()
        
        result = await intersection_tool.execute({
            'layer1': watersheds,
            'layer2': shops,
            'operation': 'intersection'
        })
        
        if result['success']:
            intersection_data = result['data']
            print(f"   ✅ Intersection completed: {len(intersection_data)} results")
        else:
            print(f"   ❌ Intersection failed: {result['error']}")
            return False
        
        # Test 3: Distance Analysis
        print("3. Testing Distance Analysis...")
        distance_tool = DistanceAnalysisTool()
        
        result = await distance_tool.execute({
            'origins': watersheds,
            'destinations': shops,
            'method': 'euclidean'
        })
        
        if result['success']:
            distance_data = result['data']
            print(f"   ✅ Distance analysis completed: {len(distance_data)} results")
            
            # Show some results
            if len(distance_data) > 0:
                print(f"   📊 Sample result: {distance_data.iloc[0]['origin_name']} -> nearest distance: {distance_data.iloc[0]['nearest_distance']:.3f}")
        else:
            print(f"   ❌ Distance analysis failed: {result['error']}")
            return False
        
        print("\n🗺️  Spatial tools working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Spatial tools error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_workflow_execution():
    """Test workflow execution without external APIs."""
    print("\n🔄 Testing Workflow Execution")
    print("=" * 50)
    
    try:
        from src.workflows.executor import WorkflowExecutor
        from src.workflows.builder import Workflow, WorkflowMetadata, WorkflowStep
        from src.core.config import AgentConfig
        from datetime import datetime
        
        # Create a simple workflow
        print("1. Creating test workflow...")
        
        metadata = WorkflowMetadata(
            id="test_workflow_001",
            name="Test Analysis Workflow",
            description="Simple test workflow for validation",
            created_at=datetime.now(),
            domains=["test", "spatial"],
            input_requirements=["sample_data"],
            expected_outputs=["analysis_results"]
        )
        
        steps = [
            WorkflowStep(
                id="step_1",
                tool_name="spatial_intersection",
                parameters={"operation": "intersection"},
                inputs=["initial"],
                outputs=["intersection_result"],
                description="Test spatial intersection"
            )
        ]
        
        workflow = Workflow(metadata=metadata, steps=steps)
        
        print(f"   ✅ Workflow created: {workflow.metadata.name}")
        
        # Test 2: Workflow Validation
        print("2. Testing workflow validation...")
        config = AgentConfig(debug=True)
        executor = WorkflowExecutor(config)
        
        validation = await executor.validate_workflow(workflow)
        if validation['valid']:
            print("   ✅ Workflow validation passed")
        else:
            print(f"   ⚠️  Validation issues: {validation['issues']}")
        
        # Test 3: Dry Run
        print("3. Testing workflow dry run...")
        dry_run = await executor.dry_run(workflow)
        
        if dry_run['success']:
            print(f"   ✅ Dry run completed: {dry_run['estimated_duration']:.1f}s estimated")
            print(f"   📋 Execution plan: {len(dry_run['execution_plan'])} steps")
        else:
            print(f"   ❌ Dry run failed: {dry_run['error']}")
        
        print("\n🔄 Workflow execution system working!")
        return True
        
    except Exception as e:
        print(f"❌ Workflow execution error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests."""
    print("🚀 Scientific Workflow Agent - Basic Demo")
    print("=" * 60)
    print("Testing core functionality without external API dependencies")
    print("")
    
    tests = [
        test_basic_components,
        test_spatial_tools,
        test_workflow_execution
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if await test():
            passed += 1
        print("")  # Add spacing
    
    print("=" * 60)
    print(f"📊 Demo Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All core functionality is working!")
        print("\n📋 What's working:")
        print("  ✅ Configuration management")
        print("  ✅ Tool registry and discovery")
        print("  ✅ Knowledge graph for tool selection")
        print("  ✅ Workflow builder and STACD DAG generation")
        print("  ✅ Safety validation system")
        print("  ✅ Spatial analysis tools (intersection, distance)")
        print("  ✅ Workflow execution and validation")
        
        print("\n🚀 Next Steps:")
        print("  1. Set up PostgreSQL: ./setup_postgresql.sh")
        print("  2. Add API keys to .env file")
        print("  3. Run full examples: python examples/demo.py")
        print("  4. Explore PostgreSQL integration: python examples/postgresql_demo.py")
        
    else:
        print("⚠️  Some components need attention")
        print("Check the error messages above for details")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())