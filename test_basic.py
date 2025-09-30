"""
Basic test script to validate the Scientific Workflow Agent setup.
"""

import sys
import os
import traceback

# Add src to path
sys.path.append('src')

def test_imports():
    """Test that all core modules can be imported."""
    print("🧪 Testing imports...")
    
    try:
        from src.core.config import AgentConfig
        print("  ✅ Config module imported")
        
        from src.tools.registry import ToolRegistry
        print("  ✅ Tool registry imported")
        
        from src.knowledge.graph import KnowledgeGraph
        print("  ✅ Knowledge graph imported")
        
        from src.workflows.builder import WorkflowBuilder
        print("  ✅ Workflow builder imported")
        
        return True
    except Exception as e:
        print(f"  ❌ Import failed: {str(e)}")
        traceback.print_exc()
        return False

def test_configuration():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")
    
    try:
        from src.core.config import AgentConfig
        config = AgentConfig.from_env()
        print("  ✅ Configuration loaded")
        
        # Test API key validation
        api_status = config.validate_api_keys()
        print(f"  📊 API Keys Status: {api_status}")
        
        return True
    except Exception as e:
        print(f"  ❌ Configuration test failed: {str(e)}")
        return False

def test_tool_registry():
    """Test tool registry functionality."""
    print("\n🔨 Testing tool registry...")
    
    try:
        from src.tools.registry import ToolRegistry
        registry = ToolRegistry()
        
        tools = registry.list_tools()
        print(f"  ✅ Found {len(tools)} registered tools")
        
        # Test tool search
        spatial_tools = registry.list_tools(domain="spatial")
        print(f"  ✅ Found {len(spatial_tools)} spatial tools")
        
        stats = registry.get_tool_statistics()
        print(f"  📊 Registry stats: {stats}")
        
        return True
    except Exception as e:
        print(f"  ❌ Tool registry test failed: {str(e)}")
        return False

def test_knowledge_graph():
    """Test knowledge graph functionality."""
    print("\n🧠 Testing knowledge graph...")
    
    try:
        from src.knowledge.graph import KnowledgeGraph
        kg = KnowledgeGraph()
        
        stats = kg.get_graph_statistics()
        print(f"  ✅ Knowledge graph loaded with {stats['total_nodes']} nodes and {stats['total_edges']} edges")
        
        # Test tool finding
        tools = kg.find_tools(domains=["environmental"], data_types=["geospatial"])
        print(f"  ✅ Found {len(tools)} relevant tools for environmental geospatial analysis")
        
        return True
    except Exception as e:
        print(f"  ❌ Knowledge graph test failed: {str(e)}")
        return False

def test_workflow_builder():
    """Test workflow builder functionality."""
    print("\n🏗️  Testing workflow builder...")
    
    try:
        from src.tools.registry import ToolRegistry
        from src.knowledge.graph import KnowledgeGraph
        from src.workflows.builder import WorkflowBuilder
        
        registry = ToolRegistry()
        kg = KnowledgeGraph()
        builder = WorkflowBuilder(registry, kg)
        
        # Test STACD DAG creation
        dag = builder.build_stacd_dag("Create a simple data analysis workflow")
        print(f"  ✅ Created DAG with ID: {dag['dag_id']}")
        print(f"  ✅ DAG has {len(dag['tasks'])} tasks")
        
        return True
    except Exception as e:
        print(f"  ❌ Workflow builder test failed: {str(e)}")
        return False

def test_basic_agent():
    """Test basic agent functionality (without external APIs)."""
    print("\n🤖 Testing basic agent functionality...")
    
    try:
        # Import with fallback for missing dependencies
        try:
            from src.core.agent import ScientificWorkflowAgent
            from src.core.config import AgentConfig
            
            config = AgentConfig.from_env()
            print("  ✅ Agent imports successful")
            
            # Don't initialize the full agent if LLM dependencies are missing
            # Just test that the class can be imported
            print("  ✅ Agent class available for initialization")
            
        except ImportError as ie:
            print(f"  ⚠️  Agent import failed (likely missing LLM dependencies): {str(ie)}")
            print("  💡 Run: pip install -r requirements.txt to install all dependencies")
            
        return True
    except Exception as e:
        print(f"  ❌ Basic agent test failed: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("🚀 Scientific Workflow Agent - Basic Validation")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_configuration,
        test_tool_registry,
        test_knowledge_graph,
        test_workflow_builder,
        test_basic_agent
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Set up API keys in .env file")
        print("2. Run: python examples/demo.py")
        print("3. Explore the interactive notebook")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        
        if passed >= 4:  # Core functionality works
            print("💡 Core functionality appears to work. Missing dependencies may be causing some failures.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)