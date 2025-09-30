"""
Database management for PostgreSQL with PostGIS support.

This module handles database initialization, schema creation, and spatial data operations.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, DateTime, JSON, Text, Boolean, Float
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
from geoalchemy2.functions import ST_AsGeoJSON, ST_GeomFromGeoJSON
import uuid

from ..core.config import AgentConfig

Base = declarative_base()


class WorkflowExecution(Base):
    """Model for workflow execution records."""
    __tablename__ = 'workflow_executions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(String, nullable=False, index=True)
    session_id = Column(String, nullable=False, index=True)
    query = Column(Text, nullable=False)
    context = Column(JSON)
    status = Column(String, nullable=False, default='running')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)
    results = Column(JSON)
    error_message = Column(Text)
    insights = Column(JSON)


class WorkflowStep(Base):
    """Model for individual workflow steps."""
    __tablename__ = 'workflow_steps'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    step_id = Column(String, nullable=False)
    tool_name = Column(String, nullable=False)
    parameters = Column(JSON)
    inputs = Column(JSON)
    outputs = Column(JSON)
    status = Column(String, nullable=False, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)
    results = Column(JSON)
    error_message = Column(Text)


class SpatialData(Base):
    """Model for storing spatial analysis results."""
    __tablename__ = 'spatial_data'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    data_type = Column(String, nullable=False, index=True)  # watersheds, places, analysis_results
    name = Column(String)
    properties = Column(JSON)
    geometry = Column(Geometry('GEOMETRY', srid=4326))  # WGS84
    created_at = Column(DateTime, default=datetime.utcnow)


class ToolUsage(Base):
    """Model for tracking tool usage statistics."""
    __tablename__ = 'tool_usage'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tool_name = Column(String, nullable=False, index=True)
    execution_id = Column(UUID(as_uuid=True), nullable=False)
    parameters = Column(JSON)
    success = Column(Boolean, nullable=False)
    duration_seconds = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class DatabaseManager:
    """Manager for PostgreSQL database operations."""
    
    def __init__(self, config: AgentConfig):
        """Initialize the database manager."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Create sync and async engines
        self.sync_engine = create_engine(
            config.database.url,
            echo=config.database.echo,
            pool_size=config.database.pool_size,
            max_overflow=config.database.max_overflow,
            pool_timeout=config.database.pool_timeout
        )
        
        # Convert PostgreSQL URL to async format
        async_url = config.database.url.replace("postgresql://", "postgresql+asyncpg://")
        self.async_engine = create_async_engine(
            async_url,
            echo=config.database.echo,
            pool_size=config.database.pool_size,
            max_overflow=config.database.max_overflow
        )
        
        # Create session makers
        self.sync_session = sessionmaker(bind=self.sync_engine)
        self.async_session = async_sessionmaker(bind=self.async_engine, class_=AsyncSession)
        
    async def initialize_database(self):
        """Initialize database schema and PostGIS extensions."""
        self.logger.info("Initializing database schema...")
        
        try:
            # Create PostGIS extension if enabled
            if self.config.database.enable_postgis:
                await self._enable_postgis()
            
            # Create all tables
            async with self.async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            
            self.logger.info("Database initialization completed successfully")
            
        except Exception as e:
            self.logger.error(f"Database initialization failed: {str(e)}")
            raise
    
    async def _enable_postgis(self):
        """Enable PostGIS extension in the database."""
        try:
            async with self.async_engine.begin() as conn:
                # Enable PostGIS extension
                await conn.execute("CREATE EXTENSION IF NOT EXISTS postgis")
                await conn.execute("CREATE EXTENSION IF NOT EXISTS postgis_topology")
                
                self.logger.info("PostGIS extensions enabled")
                
        except Exception as e:
            self.logger.warning(f"Could not enable PostGIS extensions: {str(e)}")
    
    async def save_workflow_execution(self, execution_data: Dict[str, Any]) -> str:
        """Save workflow execution to database."""
        try:
            async with self.async_session() as session:
                execution = WorkflowExecution(
                    workflow_id=execution_data.get('workflow_id'),
                    session_id=execution_data.get('session_id'),
                    query=execution_data.get('query', ''),
                    context=execution_data.get('context'),
                    status=execution_data.get('status', 'completed'),
                    duration_seconds=execution_data.get('duration_seconds'),
                    results=execution_data.get('results'),
                    error_message=execution_data.get('error'),
                    insights=execution_data.get('insights'),
                    completed_at=datetime.utcnow() if execution_data.get('status') == 'completed' else None
                )
                
                session.add(execution)
                await session.commit()
                
                execution_id = str(execution.id)
                self.logger.info(f"Saved workflow execution: {execution_id}")
                
                return execution_id
                
        except Exception as e:
            self.logger.error(f"Error saving workflow execution: {str(e)}")
            raise
    
    async def save_workflow_steps(self, execution_id: str, steps_data: List[Dict[str, Any]]):
        """Save workflow steps to database."""
        try:
            async with self.async_session() as session:
                for step_data in steps_data:
                    step = WorkflowStep(
                        execution_id=execution_id,
                        step_id=step_data.get('step_id'),
                        tool_name=step_data.get('tool_name'),
                        parameters=step_data.get('parameters'),
                        inputs=step_data.get('inputs'),
                        outputs=step_data.get('outputs'),
                        status=step_data.get('status', 'completed'),
                        duration_seconds=step_data.get('duration_seconds'),
                        results=step_data.get('results'),
                        error_message=step_data.get('error'),
                        completed_at=datetime.utcnow() if step_data.get('status') == 'completed' else None
                    )
                    session.add(step)
                
                await session.commit()
                self.logger.info(f"Saved {len(steps_data)} workflow steps for execution {execution_id}")
                
        except Exception as e:
            self.logger.error(f"Error saving workflow steps: {str(e)}")
            raise
    
    async def save_spatial_data(self, execution_id: str, spatial_data: List[Dict[str, Any]]):
        """Save spatial analysis results to database with PostGIS support."""
        try:
            async with self.async_session() as session:
                for item in spatial_data:
                    # Convert geometry to PostGIS format
                    geometry = None
                    if 'geometry' in item and item['geometry']:
                        if isinstance(item['geometry'], dict):
                            # GeoJSON format
                            geometry = ST_GeomFromGeoJSON(json.dumps(item['geometry']))
                        else:
                            # Assume WKT or other format
                            geometry = item['geometry']
                    
                    spatial_record = SpatialData(
                        execution_id=execution_id,
                        data_type=item.get('data_type', 'unknown'),
                        name=item.get('name'),
                        properties=item.get('properties', {}),
                        geometry=geometry
                    )
                    session.add(spatial_record)
                
                await session.commit()
                self.logger.info(f"Saved {len(spatial_data)} spatial records for execution {execution_id}")
                
        except Exception as e:
            self.logger.error(f"Error saving spatial data: {str(e)}")
            raise
    
    async def get_workflow_history(self, session_id: Optional[str] = None, 
                                 limit: int = 50) -> List[Dict[str, Any]]:
        """Get workflow execution history."""
        try:
            async with self.async_session() as session:
                query = session.query(WorkflowExecution)
                
                if session_id:
                    query = query.filter(WorkflowExecution.session_id == session_id)
                
                query = query.order_by(WorkflowExecution.created_at.desc()).limit(limit)
                
                results = await query.all()
                
                history = []
                for result in results:
                    history.append({
                        'id': str(result.id),
                        'workflow_id': result.workflow_id,
                        'session_id': result.session_id,
                        'query': result.query,
                        'status': result.status,
                        'created_at': result.created_at.isoformat(),
                        'duration_seconds': result.duration_seconds,
                        'insights': result.insights
                    })
                
                return history
                
        except Exception as e:
            self.logger.error(f"Error getting workflow history: {str(e)}")
            return []
    
    async def get_spatial_analysis_results(self, execution_id: str) -> List[Dict[str, Any]]:
        """Get spatial analysis results with geometry as GeoJSON."""
        try:
            async with self.async_session() as session:
                # Query with PostGIS function to convert geometry to GeoJSON
                query = session.query(
                    SpatialData.id,
                    SpatialData.data_type,
                    SpatialData.name,
                    SpatialData.properties,
                    ST_AsGeoJSON(SpatialData.geometry).label('geometry_json'),
                    SpatialData.created_at
                ).filter(SpatialData.execution_id == execution_id)
                
                results = await query.all()
                
                spatial_results = []
                for result in results:
                    spatial_results.append({
                        'id': str(result.id),
                        'data_type': result.data_type,
                        'name': result.name,
                        'properties': result.properties,
                        'geometry': json.loads(result.geometry_json) if result.geometry_json else None,
                        'created_at': result.created_at.isoformat()
                    })
                
                return spatial_results
                
        except Exception as e:
            self.logger.error(f"Error getting spatial results: {str(e)}")
            return []
    
    async def get_tool_usage_statistics(self) -> Dict[str, Any]:
        """Get tool usage statistics."""
        try:
            async with self.async_session() as session:
                # Tool usage counts
                tool_counts = await session.execute("""
                    SELECT tool_name, COUNT(*) as usage_count, 
                           AVG(duration_seconds) as avg_duration,
                           SUM(CASE WHEN success THEN 1 ELSE 0 END) as success_count
                    FROM tool_usage 
                    GROUP BY tool_name 
                    ORDER BY usage_count DESC
                """)
                
                stats = {
                    'tool_usage': [
                        {
                            'tool_name': row.tool_name,
                            'usage_count': row.usage_count,
                            'avg_duration': float(row.avg_duration) if row.avg_duration else 0,
                            'success_rate': row.success_count / row.usage_count if row.usage_count > 0 else 0
                        }
                        for row in tool_counts
                    ]
                }
                
                return stats
                
        except Exception as e:
            self.logger.error(f"Error getting tool statistics: {str(e)}")
            return {}
    
    async def cleanup_old_data(self, days_old: int = 30):
        """Clean up old workflow data."""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_old)
            
            async with self.async_session() as session:
                # Delete old executions and related data
                deleted_executions = await session.execute(
                    "DELETE FROM workflow_executions WHERE created_at < :cutoff",
                    {"cutoff": cutoff_date}
                )
                
                await session.commit()
                
                self.logger.info(f"Cleaned up {deleted_executions.rowcount} old workflow executions")
                
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {str(e)}")
    
    async def close(self):
        """Close database connections."""
        await self.async_engine.dispose()
        self.sync_engine.dispose()
        self.logger.info("Database connections closed")