"""
CoRE Stack API integration module.

This module provides integration with the CoRE Stack APIs for accessing
micro-watershed data, rainfall, runoff, land-use changes, and other
environmental analytics.
"""

import asyncio
import aiohttp
import json
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, Polygon, box
import logging

from ..core.config import APIConfig


@dataclass
class CoreStackQuery:
    """Query parameters for CoRE Stack API."""
    tehsil: str
    data_type: str  # rainfall, runoff, land_use, drought, etc.
    time_range: Optional[Dict[str, str]] = None
    spatial_filter: Optional[Dict[str, Any]] = None
    aggregation: Optional[str] = None


@dataclass
class CoreStackResponse:
    """Response from CoRE Stack API."""
    success: bool
    data: Optional[Union[gpd.GeoDataFrame, pd.DataFrame]]
    metadata: Dict[str, Any]
    error: Optional[str] = None


class CoreStackAPI:
    """
    Client for accessing CoRE Stack APIs.
    
    Provides methods to fetch micro-watershed data, environmental analytics,
    and other geospatial datasets from the CoRE Stack platform.
    """
    
    def __init__(self, config: APIConfig):
        """Initialize the CoRE Stack API client."""
        self.config = config
        self.base_url = config.core_stack_base_url
        self.api_key = config.core_stack_api_key
        self.timeout = config.request_timeout
        self.max_retries = config.max_retries
        
        self.logger = logging.getLogger(__name__)
        
        # API endpoints
        self.endpoints = {
            "watersheds": "/api/v1/watersheds",
            "analytics": "/api/v1/analytics",
            "rainfall": "/api/v1/rainfall",
            "runoff": "/api/v1/runoff",
            "land_use": "/api/v1/land-use",
            "drought": "/api/v1/drought",
            "tree_cover": "/api/v1/tree-cover",
            "cropping_intensity": "/api/v1/cropping-intensity"
        }
        
        if not self.api_key:
            self.logger.warning("CoRE Stack API key not configured")
    
    async def _make_request(self, 
                          endpoint: str, 
                          params: Dict[str, Any] = None,
                          method: str = "GET") -> Dict[str, Any]:
        """Make an HTTP request to the CoRE Stack API."""
        if not self.api_key:
            raise ValueError("CoRE Stack API key not configured")
        
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
            for attempt in range(self.max_retries):
                try:
                    if method.upper() == "GET":
                        async with session.get(url, headers=headers, params=params) as response:
                            if response.status == 200:
                                return await response.json()
                            elif response.status == 429:  # Rate limited
                                await asyncio.sleep(2 ** attempt)
                                continue
                            else:
                                response.raise_for_status()
                    
                except aiohttp.ClientError as e:
                        if attempt == self.max_retries - 1:
                            raise
                        await asyncio.sleep(2 ** attempt)
        
        raise Exception(f"Failed to make request after {self.max_retries} attempts")
    
    async def get_watersheds(self, 
                           tehsil: str,
                           include_geometry: bool = True) -> CoreStackResponse:
        """
        Get micro-watershed data for a specific tehsil.
        
        Args:
            tehsil: Name of the tehsil
            include_geometry: Whether to include watershed geometries
            
        Returns:
            CoreStackResponse with watershed data
        """
        try:
            params = {
                "tehsil": tehsil,
                "include_geometry": include_geometry
            }
            
            data = await self._make_request(self.endpoints["watersheds"], params)
            
            # Convert to GeoDataFrame if geometry is included
            if include_geometry and "features" in data:
                gdf = gpd.GeoDataFrame.from_features(data["features"])
                return CoreStackResponse(
                    success=True,
                    data=gdf,
                    metadata=data.get("metadata", {})
                )
            else:
                df = pd.DataFrame(data.get("data", []))
                return CoreStackResponse(
                    success=True,
                    data=df,
                    metadata=data.get("metadata", {})
                )
        
        except Exception as e:
            self.logger.error(f"Error fetching watersheds for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_rainfall_data(self, 
                              tehsil: str,
                              time_range: Optional[Dict[str, str]] = None,
                              aggregation: str = "monthly") -> CoreStackResponse:
        """
        Get rainfall data for micro-watersheds in a tehsil.
        
        Args:
            tehsil: Name of the tehsil
            time_range: Time range dict with 'start' and 'end' dates
            aggregation: Temporal aggregation (monthly, seasonal, annual)
            
        Returns:
            CoreStackResponse with rainfall data
        """
        try:
            params = {
                "tehsil": tehsil,
                "aggregation": aggregation
            }
            
            if time_range:
                params.update(time_range)
            
            data = await self._make_request(self.endpoints["rainfall"], params)
            
            df = pd.DataFrame(data.get("data", []))
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"])
            
            return CoreStackResponse(
                success=True,
                data=df,
                metadata=data.get("metadata", {})
            )
        
        except Exception as e:
            self.logger.error(f"Error fetching rainfall data for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_land_use_data(self, 
                              tehsil: str,
                              years: Optional[List[int]] = None,
                              include_changes: bool = True) -> CoreStackResponse:
        """
        Get land use data and changes for micro-watersheds.
        
        Args:
            tehsil: Name of the tehsil
            years: List of years to include
            include_changes: Whether to include land use change analysis
            
        Returns:
            CoreStackResponse with land use data
        """
        try:
            params = {
                "tehsil": tehsil,
                "include_changes": include_changes
            }
            
            if years:
                params["years"] = ",".join(map(str, years))
            
            data = await self._make_request(self.endpoints["land_use"], params)
            
            # Convert to GeoDataFrame for spatial data
            if "features" in data:
                gdf = gpd.GeoDataFrame.from_features(data["features"])
                return CoreStackResponse(
                    success=True,
                    data=gdf,
                    metadata=data.get("metadata", {})
                )
            else:
                df = pd.DataFrame(data.get("data", []))
                return CoreStackResponse(
                    success=True,
                    data=df,
                    metadata=data.get("metadata", {})
                )
        
        except Exception as e:
            self.logger.error(f"Error fetching land use data for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_tree_cover_data(self, 
                                tehsil: str,
                                years: Optional[List[int]] = None,
                                include_loss: bool = True) -> CoreStackResponse:
        """
        Get tree cover data and forest loss analysis.
        
        Args:
            tehsil: Name of the tehsil
            years: List of years to analyze
            include_loss: Whether to include forest loss analysis
            
        Returns:
            CoreStackResponse with tree cover data
        """
        try:
            params = {
                "tehsil": tehsil,
                "include_loss": include_loss
            }
            
            if years:
                params["years"] = ",".join(map(str, years))
            
            data = await self._make_request(self.endpoints["tree_cover"], params)
            
            if "features" in data:
                gdf = gpd.GeoDataFrame.from_features(data["features"])
                return CoreStackResponse(
                    success=True,
                    data=gdf,
                    metadata=data.get("metadata", {})
                )
            else:
                df = pd.DataFrame(data.get("data", []))
                return CoreStackResponse(
                    success=True,
                    data=df,
                    metadata=data.get("metadata", {})
                )
        
        except Exception as e:
            self.logger.error(f"Error fetching tree cover data for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_drought_data(self, 
                             tehsil: str,
                             time_range: Optional[Dict[str, str]] = None,
                             severity_threshold: Optional[float] = None) -> CoreStackResponse:
        """
        Get drought incidence and severity data.
        
        Args:
            tehsil: Name of the tehsil
            time_range: Time range for analysis
            severity_threshold: Minimum severity threshold
            
        Returns:
            CoreStackResponse with drought data
        """
        try:
            params = {"tehsil": tehsil}
            
            if time_range:
                params.update(time_range)
            
            if severity_threshold:
                params["severity_threshold"] = severity_threshold
            
            data = await self._make_request(self.endpoints["drought"], params)
            
            df = pd.DataFrame(data.get("data", []))
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"])
            
            return CoreStackResponse(
                success=True,
                data=df,
                metadata=data.get("metadata", {})
            )
        
        except Exception as e:
            self.logger.error(f"Error fetching drought data for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_cropping_intensity(self, 
                                   tehsil: str,
                                   years: Optional[List[int]] = None) -> CoreStackResponse:
        """
        Get cropping intensity analysis for watersheds.
        
        Args:
            tehsil: Name of the tehsil
            years: List of years to analyze
            
        Returns:
            CoreStackResponse with cropping intensity data
        """
        try:
            params = {"tehsil": tehsil}
            
            if years:
                params["years"] = ",".join(map(str, years))
            
            data = await self._make_request(self.endpoints["cropping_intensity"], params)
            
            if "features" in data:
                gdf = gpd.GeoDataFrame.from_features(data["features"])
                return CoreStackResponse(
                    success=True,
                    data=gdf,
                    metadata=data.get("metadata", {})
                )
            else:
                df = pd.DataFrame(data.get("data", []))
                return CoreStackResponse(
                    success=True,
                    data=df,
                    metadata=data.get("metadata", {})
                )
        
        except Exception as e:
            self.logger.error(f"Error fetching cropping intensity for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def search_watersheds_by_criteria(self, 
                                          criteria: Dict[str, Any],
                                          limit: int = 100) -> CoreStackResponse:
        """
        Search watersheds based on specific criteria.
        
        Args:
            criteria: Search criteria (e.g., rainfall_range, land_use_type, etc.)
            limit: Maximum number of results
            
        Returns:
            CoreStackResponse with matching watersheds
        """
        try:
            params = {
                "limit": limit,
                **criteria
            }
            
            endpoint = f"{self.endpoints['watersheds']}/search"
            data = await self._make_request(endpoint, params)
            
            if "features" in data:
                gdf = gpd.GeoDataFrame.from_features(data["features"])
                return CoreStackResponse(
                    success=True,
                    data=gdf,
                    metadata=data.get("metadata", {})
                )
            else:
                df = pd.DataFrame(data.get("data", []))
                return CoreStackResponse(
                    success=True,
                    data=df,
                    metadata=data.get("metadata", {})
                )
        
        except Exception as e:
            self.logger.error(f"Error searching watersheds: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )
    
    async def get_analytics_summary(self, tehsil: str) -> CoreStackResponse:
        """
        Get comprehensive analytics summary for a tehsil.
        
        Args:
            tehsil: Name of the tehsil
            
        Returns:
            CoreStackResponse with analytics summary
        """
        try:
            params = {"tehsil": tehsil}
            
            data = await self._make_request(self.endpoints["analytics"], params)
            
            return CoreStackResponse(
                success=True,
                data=pd.DataFrame([data.get("summary", {})]),
                metadata=data.get("metadata", {})
            )
        
        except Exception as e:
            self.logger.error(f"Error fetching analytics summary for {tehsil}: {str(e)}")
            return CoreStackResponse(
                success=False,
                data=None,
                metadata={},
                error=str(e)
            )


class CoreStackWatershedTool:
    """Tool wrapper for CoRE Stack watershed data access."""
    
    def __init__(self, api: CoreStackAPI):
        """Initialize the tool with CoRE Stack API instance."""
        self.api = api
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the watershed data tool.
        
        Args:
            parameters: Tool parameters including tehsil and data_type
            
        Returns:
            Tool execution results
        """
        tehsil = parameters.get("tehsil")
        data_type = parameters.get("data_type", "watersheds")
        
        if not tehsil:
            return {
                "success": False,
                "error": "Tehsil parameter is required"
            }
        
        try:
            if data_type == "watersheds":
                response = await self.api.get_watersheds(tehsil)
            elif data_type == "rainfall":
                response = await self.api.get_rainfall_data(tehsil)
            elif data_type == "land_use":
                response = await self.api.get_land_use_data(tehsil)
            elif data_type == "tree_cover":
                response = await self.api.get_tree_cover_data(tehsil)
            elif data_type == "drought":
                response = await self.api.get_drought_data(tehsil)
            elif data_type == "cropping_intensity":
                response = await self.api.get_cropping_intensity(tehsil)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported data type: {data_type}"
                }
            
            if response.success:
                return {
                    "success": True,
                    "data": response.data,
                    "metadata": response.metadata,
                    "data_type": data_type,
                    "tehsil": tehsil
                }
            else:
                return {
                    "success": False,
                    "error": response.error
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }