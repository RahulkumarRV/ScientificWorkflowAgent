"""
Test database connection and basic functionality.
"""

import sys
import os
import asyncio
sys.path.append('src')

async def test_database_connection():
    """Test basic database connection."""
    print("🐘 Testing PostgreSQL Connection...")
    
    try:
        from src.core.config import AgentConfig
        from src.database.manager import DatabaseManager
        
        # Create config
        config = AgentConfig.from_env()
        print(f"  📊 Database URL: {config.database.url}")
        
        # Test connection
        db_manager = DatabaseManager(config)
        
        # Initialize database (create tables)
        await db_manager.initialize_database()
        print("  ✅ Database initialized successfully")
        
        # Test saving a sample workflow
        execution_data = {
            "workflow_id": "test_001",
            "session_id": "session_001", 
            "query": "Test query for database integration",
            "context": {"test": True},
            "status": "completed",
            "duration_seconds": 1.5,
            "results": {"message": "Test successful"},
            "insights": {"key_findings": ["Database integration works"]}
        }
        
        execution_id = await db_manager.save_workflow_execution(execution_data)
        print(f"  ✅ Workflow saved with ID: {execution_id}")
        
        # Test retrieving workflow history
        history = await db_manager.get_workflow_history(limit=5)
        print(f"  ✅ Retrieved {len(history)} workflow records")
        
        # Test statistics
        stats = await db_manager.get_tool_usage_statistics()
        print(f"  📊 Tool usage stats available")
        
        # Close connections
        await db_manager.close()
        print("  ✅ Database connections closed")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Database test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_spatial_data():
    """Test spatial data storage (if PostGIS is available)."""
    print("\n🗺️  Testing Spatial Data Storage...")
    
    try:
        from src.core.config import AgentConfig
        from src.database.manager import DatabaseManager
        import uuid
        
        config = AgentConfig.from_env()
        db_manager = DatabaseManager(config)
        
        # Create sample spatial data
        execution_id = str(uuid.uuid4())
        spatial_data = [
            {
                "data_type": "watershed",
                "name": "Test Watershed",
                "properties": {"area_km2": 15.5, "population": 1200},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]
                }
            },
            {
                "data_type": "fertilizer_shop", 
                "name": "Test Shop",
                "properties": {"type": "agricultural_supplies"},
                "geometry": {
                    "type": "Point",
                    "coordinates": [0.5, 0.5]
                }
            }
        ]
        
        await db_manager.save_spatial_data(execution_id, spatial_data)
        print(f"  ✅ Spatial data saved for execution: {execution_id}")
        
        # Retrieve spatial data
        retrieved_data = await db_manager.get_spatial_analysis_results(execution_id)
        print(f"  ✅ Retrieved {len(retrieved_data)} spatial features")
        
        if retrieved_data:
            sample = retrieved_data[0]
            print(f"  📍 Sample feature: {sample['name']} ({sample['data_type']})")
        
        await db_manager.close()
        return True
        
    except Exception as e:
        print(f"  ❌ Spatial data test failed: {str(e)}")
        # This might fail if PostGIS isn't set up yet
        print("  💡 PostGIS extensions may need to be installed")
        return False

async def main():
    """Run database tests."""
    print("🐘 PostgreSQL Integration Test")
    print("=" * 40)
    
    tests = [
        test_database_connection,
        test_spatial_data
    ]
    
    passed = 0
    for test in tests:
        if await test():
            passed += 1
    
    print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 PostgreSQL integration is working!")
        print("\n✅ Ready for:")
        print("  • Full workflow execution with persistence")
        print("  • Spatial data analysis with PostGIS")
        print("  • Multi-agent collaboration")
        print("  • Historical analysis and trends")
        
    elif passed > 0:
        print("\n⚠️  Basic database works, PostGIS may need setup")
        print("  💡 Run: ./setup_postgresql.sh to complete PostGIS setup")
        
    else:
        print("\n❌ Database integration needs attention")
        print("  💡 Check PostgreSQL installation and configuration")

if __name__ == "__main__":
    asyncio.run(main())