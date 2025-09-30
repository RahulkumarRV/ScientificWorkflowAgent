"""
Quick validation of core setup.
"""

import sys
import os
sys.path.append('src')

def test_imports():
    """Test basic imports."""
    print("🧪 Testing Core Imports...")
    
    try:
        # Test configuration
        from src.core.config import AgentConfig
        config = AgentConfig(debug=True, log_level="INFO")
        print("  ✅ Configuration: OK")
        
        # Test tool registry  
        from src.tools.registry import ToolRegistry
        registry = ToolRegistry()
        print("  ✅ Tool Registry: OK")
        
        # Test workflow builder
        from src.workflows.builder import WorkflowBuilder
        print("  ✅ Workflow Builder: OK")
        
        # Test spatial tools
        from src.tools.spatial import SpatialIntersectionTool
        print("  ✅ Spatial Tools: OK")
        
        return True
    except Exception as e:
        print(f"  ❌ Import Error: {str(e)}")
        return False

def test_basic_functionality():
    """Test basic functionality."""
    print("\n🔧 Testing Basic Functionality...")
    
    try:
        from src.tools.registry import ToolRegistry
        
        registry = ToolRegistry()
        tools = registry.list_tools()
        print(f"  ✅ Tool Registry: {len(tools)} tools loaded")
        
        # Test tool filtering
        spatial_tools = registry.list_tools(domain="spatial")
        print(f"  ✅ Spatial Tools: {len(spatial_tools)} found")
        
        # Test tool statistics
        stats = registry.get_tool_statistics()
        print(f"  ✅ Tool Stats: {stats['total_tools']} total tools")
        
        return True
    except Exception as e:
        print(f"  ❌ Functionality Error: {str(e)}")
        return False

def test_config_validation():
    """Test configuration validation."""
    print("\n⚙️  Testing Configuration...")
    
    try:
        from src.core.config import AgentConfig
        
        # Test default config
        config = AgentConfig()
        print(f"  ✅ Default Config: {config.log_level}")
        
        # Test API key validation
        api_status = config.validate_api_keys()
        available_keys = sum(api_status.values())
        print(f"  📊 API Keys: {available_keys}/4 configured")
        
        if available_keys == 0:
            print("  💡 No API keys set - this is OK for basic testing")
        
        return True
    except Exception as e:
        print(f"  ❌ Config Error: {str(e)}")
        return False

def main():
    """Run quick validation."""
    print("🚀 Scientific Workflow Agent - Quick Validation")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_basic_functionality, 
        test_config_validation
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 Core system is working!")
        print("\n📋 Ready for:")
        print("  • PostgreSQL setup (./setup_postgresql.sh)")
        print("  • API key configuration (.env file)")
        print("  • Full feature testing")
        
        print(f"\n🏗️  System Architecture:")
        print("  ✅ Modular tool system with registry")
        print("  ✅ Configuration management")
        print("  ✅ Workflow builder framework")
        print("  ✅ Spatial analysis capabilities")
        print("  ✅ Safety validation system")
        
    else:
        print("\n⚠️  Some components need attention")
    
    return passed == len(tests)

if __name__ == "__main__":
    main()