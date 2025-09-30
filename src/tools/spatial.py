"""
Spatial analysis tools for geospatial operations.

This module provides tools for spatial intersection, distance analysis,
and other geometric operations commonly used in environmental and
agricultural research.
"""

import logging
from typing import Dict, List, Any, Optional, Union, Tuple
import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
import warnings
warnings.filterwarnings('ignore')


class SpatialIntersectionTool:
    """Tool for performing spatial intersection operations."""
    
    def __init__(self):
        """Initialize the spatial intersection tool."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute spatial intersection analysis.
        
        Args:
            parameters: Tool parameters including layer1, layer2, and operation
            
        Returns:
            Tool execution results with intersection data
        """
        try:
            layer1 = parameters.get("layer1")
            layer2 = parameters.get("layer2")
            operation = parameters.get("operation", "intersection")
            
            if layer1 is None or layer2 is None:
                return {
                    "success": False,
                    "error": "Both layer1 and layer2 parameters are required"
                }
            
            # Convert inputs to GeoDataFrames if needed
            gdf1 = self._ensure_geodataframe(layer1)
            gdf2 = self._ensure_geodataframe(layer2)
            
            if gdf1.empty or gdf2.empty:
                return {
                    "success": False,
                    "error": "One or both input layers are empty"
                }
            
            # Ensure same CRS
            if gdf1.crs != gdf2.crs:
                gdf2 = gdf2.to_crs(gdf1.crs)
            
            # Perform spatial operation
            if operation == "intersection":
                result = gpd.overlay(gdf1, gdf2, how='intersection')
            elif operation == "union":
                result = gpd.overlay(gdf1, gdf2, how='union')
            elif operation == "difference":
                result = gpd.overlay(gdf1, gdf2, how='difference')
            elif operation == "identity":
                result = gpd.overlay(gdf1, gdf2, how='identity')
            else:
                return {
                    "success": False,
                    "error": f"Unsupported operation: {operation}"
                }
            
            # Calculate additional metrics
            if not result.empty:
                result = self._calculate_spatial_metrics(result, gdf1, gdf2)
            
            return {
                "success": True,
                "data": result,
                "metadata": {
                    "operation": operation,
                    "input1_features": len(gdf1),
                    "input2_features": len(gdf2),
                    "output_features": len(result),
                    "crs": str(result.crs) if not result.empty else None
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in spatial intersection: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _ensure_geodataframe(self, data: Any) -> gpd.GeoDataFrame:
        """Ensure input data is a GeoDataFrame."""
        if isinstance(data, gpd.GeoDataFrame):
            return data
        elif isinstance(data, pd.DataFrame):
            # Try to convert DataFrame to GeoDataFrame
            if 'geometry' in data.columns:
                return gpd.GeoDataFrame(data)
            else:
                raise ValueError("DataFrame must have a geometry column")
        elif isinstance(data, dict) and 'features' in data:
            # GeoJSON-like structure
            return gpd.GeoDataFrame.from_features(data['features'])
        else:
            raise ValueError(f"Cannot convert {type(data)} to GeoDataFrame")
    
    def _calculate_spatial_metrics(self, 
                                 result: gpd.GeoDataFrame,
                                 gdf1: gpd.GeoDataFrame, 
                                 gdf2: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """Calculate additional spatial metrics for the result."""
        if result.empty:
            return result
        
        # Calculate areas if geometry is polygon
        if result.geometry.iloc[0].geom_type in ['Polygon', 'MultiPolygon']:
            # Project to equal area projection for accurate area calculation
            if result.crs.to_string() != 'EPSG:3857':
                result_projected = result.to_crs('EPSG:3857')
                result['area_m2'] = result_projected.geometry.area
                result['area_km2'] = result['area_m2'] / 1_000_000
            else:
                result['area_m2'] = result.geometry.area
                result['area_km2'] = result['area_m2'] / 1_000_000
            
            # Calculate perimeter
            result['perimeter_m'] = result.geometry.length
        
        return result


class DistanceAnalysisTool:
    """Tool for distance and accessibility analysis."""
    
    def __init__(self):
        """Initialize the distance analysis tool."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute distance analysis.
        
        Args:
            parameters: Tool parameters including origins, destinations, and method
            
        Returns:
            Tool execution results with distance analysis
        """
        try:
            origins = parameters.get("origins")
            destinations = parameters.get("destinations")
            method = parameters.get("method", "euclidean")
            max_distance = parameters.get("max_distance")
            
            if origins is None or destinations is None:
                return {
                    "success": False,
                    "error": "Both origins and destinations parameters are required"
                }
            
            # Convert inputs to GeoDataFrames
            origins_gdf = self._ensure_geodataframe(origins)
            destinations_gdf = self._ensure_geodataframe(destinations)
            
            if origins_gdf.empty or destinations_gdf.empty:
                return {
                    "success": False,
                    "error": "Origins or destinations data is empty"
                }
            
            # Ensure same CRS
            if origins_gdf.crs != destinations_gdf.crs:
                destinations_gdf = destinations_gdf.to_crs(origins_gdf.crs)
            
            # Perform distance analysis
            if method == "euclidean":
                result = self._euclidean_distance_analysis(
                    origins_gdf, destinations_gdf, max_distance
                )
            elif method == "network":
                # This would require network data and routing
                return {
                    "success": False,
                    "error": "Network distance analysis not yet implemented"
                }
            else:
                return {
                    "success": False,
                    "error": f"Unsupported distance method: {method}"
                }
            
            return {
                "success": True,
                "data": result,
                "metadata": {
                    "method": method,
                    "origins_count": len(origins_gdf),
                    "destinations_count": len(destinations_gdf),
                    "analysis_pairs": len(result),
                    "max_distance": max_distance
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in distance analysis: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _ensure_geodataframe(self, data: Any) -> gpd.GeoDataFrame:
        """Ensure input data is a GeoDataFrame."""
        if isinstance(data, gpd.GeoDataFrame):
            return data
        elif isinstance(data, pd.DataFrame):
            if 'geometry' in data.columns:
                return gpd.GeoDataFrame(data)
            else:
                raise ValueError("DataFrame must have a geometry column")
        elif isinstance(data, dict) and 'features' in data:
            return gpd.GeoDataFrame.from_features(data['features'])
        else:
            raise ValueError(f"Cannot convert {type(data)} to GeoDataFrame")
    
    def _euclidean_distance_analysis(self, 
                                   origins: gpd.GeoDataFrame,
                                   destinations: gpd.GeoDataFrame,
                                   max_distance: Optional[float] = None) -> gpd.GeoDataFrame:
        """Perform Euclidean distance analysis between origins and destinations."""
        results = []
        
        # Project to equal area projection for accurate distance calculation
        if origins.crs.to_string() != 'EPSG:3857':
            origins_proj = origins.to_crs('EPSG:3857')
            destinations_proj = destinations.to_crs('EPSG:3857')
        else:
            origins_proj = origins
            destinations_proj = destinations
        
        for i, origin in origins_proj.iterrows():
            origin_results = {
                'origin_id': i,
                'origin_geometry': origin.geometry,
                'distances': [],
                'nearest_destination_id': None,
                'nearest_distance': float('inf'),
                'destinations_within_range': 0
            }
            
            # Copy origin attributes
            for col in origins.columns:
                if col != 'geometry':
                    origin_results[f'origin_{col}'] = origin[col]
            
            for j, destination in destinations_proj.iterrows():
                distance = origin.geometry.distance(destination.geometry)
                
                # Skip if beyond max_distance
                if max_distance and distance > max_distance:
                    continue
                
                origin_results['distances'].append({
                    'destination_id': j,
                    'distance': distance
                })
                
                # Track nearest destination
                if distance < origin_results['nearest_distance']:
                    origin_results['nearest_distance'] = distance
                    origin_results['nearest_destination_id'] = j
                
                origin_results['destinations_within_range'] += 1
            
            # Calculate accessibility metrics
            if origin_results['distances']:
                distances = [d['distance'] for d in origin_results['distances']]
                origin_results['mean_distance'] = np.mean(distances)
                origin_results['median_distance'] = np.median(distances)
                origin_results['std_distance'] = np.std(distances)
                
                # Accessibility score (inverse of mean distance, normalized)
                origin_results['accessibility_score'] = 1 / (1 + origin_results['mean_distance'] / 1000)
            else:
                origin_results['mean_distance'] = None
                origin_results['median_distance'] = None
                origin_results['std_distance'] = None
                origin_results['accessibility_score'] = 0.0
            
            results.append(origin_results)
        
        # Convert to GeoDataFrame
        result_data = []
        geometries = []
        
        for result in results:
            row = {k: v for k, v in result.items() 
                  if k not in ['origin_geometry', 'distances']}
            result_data.append(row)
            geometries.append(result['origin_geometry'])
        
        result_gdf = gpd.GeoDataFrame(result_data, geometry=geometries, crs=origins_proj.crs)
        
        # Convert back to original CRS
        if origins.crs.to_string() != 'EPSG:3857':
            result_gdf = result_gdf.to_crs(origins.crs)
        
        return result_gdf
    
    def calculate_service_areas(self, 
                              origins: gpd.GeoDataFrame,
                              distances: List[float]) -> gpd.GeoDataFrame:
        """Calculate service areas (buffers) around origins."""
        service_areas = []
        
        # Project for accurate buffering
        if origins.crs.to_string() != 'EPSG:3857':
            origins_proj = origins.to_crs('EPSG:3857')
        else:
            origins_proj = origins
        
        for distance in distances:
            buffered = origins_proj.copy()
            buffered['geometry'] = buffered.geometry.buffer(distance)
            buffered['service_distance'] = distance
            service_areas.append(buffered)
        
        # Combine all service areas
        result = gpd.GeoDataFrame(pd.concat(service_areas, ignore_index=True))
        
        # Convert back to original CRS
        if origins.crs.to_string() != 'EPSG:3857':
            result = result.to_crs(origins.crs)
        
        return result


class SpatialAggregationTool:
    """Tool for spatial aggregation and zonal statistics."""
    
    def __init__(self):
        """Initialize the spatial aggregation tool."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute spatial aggregation analysis.
        
        Args:
            parameters: Tool parameters including zones, values, and statistics
            
        Returns:
            Tool execution results with aggregated statistics
        """
        try:
            zones = parameters.get("zones")
            values = parameters.get("values")
            statistics = parameters.get("statistics", ["mean", "sum", "count"])
            group_by = parameters.get("group_by")
            
            if zones is None:
                return {
                    "success": False,
                    "error": "Zones parameter is required"
                }
            
            zones_gdf = self._ensure_geodataframe(zones)
            
            if values is not None:
                values_gdf = self._ensure_geodataframe(values)
                
                # Perform spatial join and aggregation
                result = self._spatial_aggregation(zones_gdf, values_gdf, statistics, group_by)
            else:
                # Just calculate zone statistics
                result = self._zone_statistics(zones_gdf, statistics)
            
            return {
                "success": True,
                "data": result,
                "metadata": {
                    "zones_count": len(zones_gdf),
                    "values_count": len(values_gdf) if values is not None else 0,
                    "statistics": statistics,
                    "group_by": group_by
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in spatial aggregation: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _ensure_geodataframe(self, data: Any) -> gpd.GeoDataFrame:
        """Ensure input data is a GeoDataFrame."""
        if isinstance(data, gpd.GeoDataFrame):
            return data
        elif isinstance(data, pd.DataFrame):
            if 'geometry' in data.columns:
                return gpd.GeoDataFrame(data)
            else:
                raise ValueError("DataFrame must have a geometry column")
        elif isinstance(data, dict) and 'features' in data:
            return gpd.GeoDataFrame.from_features(data['features'])
        else:
            raise ValueError(f"Cannot convert {type(data)} to GeoDataFrame")
    
    def _spatial_aggregation(self, 
                           zones: gpd.GeoDataFrame,
                           values: gpd.GeoDataFrame,
                           statistics: List[str],
                           group_by: Optional[str] = None) -> gpd.GeoDataFrame:
        """Perform spatial aggregation of values within zones."""
        # Ensure same CRS
        if zones.crs != values.crs:
            values = values.to_crs(zones.crs)
        
        # Spatial join
        joined = gpd.sjoin(values, zones, how='inner', predicate='within')
        
        # Group by zone index (and optional group_by column)
        group_cols = ['index_right']
        if group_by and group_by in joined.columns:
            group_cols.append(group_by)
        
        # Calculate statistics for numeric columns
        numeric_cols = joined.select_dtypes(include=[np.number]).columns
        numeric_cols = [col for col in numeric_cols if col not in ['index_right']]
        
        aggregated_data = []
        
        for zone_idx in zones.index:
            zone_data = joined[joined['index_right'] == zone_idx]
            
            if len(zone_data) == 0:
                # No values in this zone
                agg_row = {'zone_id': zone_idx}
                for col in numeric_cols:
                    for stat in statistics:
                        agg_row[f'{col}_{stat}'] = None
            else:
                agg_row = {'zone_id': zone_idx}
                
                for col in numeric_cols:
                    if col in zone_data.columns:
                        col_values = zone_data[col].dropna()
                        
                        for stat in statistics:
                            if stat == 'mean':
                                agg_row[f'{col}_{stat}'] = col_values.mean()
                            elif stat == 'sum':
                                agg_row[f'{col}_{stat}'] = col_values.sum()
                            elif stat == 'count':
                                agg_row[f'{col}_{stat}'] = len(col_values)
                            elif stat == 'min':
                                agg_row[f'{col}_{stat}'] = col_values.min()
                            elif stat == 'max':
                                agg_row[f'{col}_{stat}'] = col_values.max()
                            elif stat == 'std':
                                agg_row[f'{col}_{stat}'] = col_values.std()
                            elif stat == 'median':
                                agg_row[f'{col}_{stat}'] = col_values.median()
            
            aggregated_data.append(agg_row)
        
        # Create result GeoDataFrame
        result_df = pd.DataFrame(aggregated_data)
        result_gdf = zones.merge(result_df, left_index=True, right_on='zone_id', how='left')
        
        return result_gdf
    
    def _zone_statistics(self, zones: gpd.GeoDataFrame, statistics: List[str]) -> gpd.GeoDataFrame:
        """Calculate basic statistics for zones (area, perimeter, etc.)."""
        result = zones.copy()
        
        # Calculate geometric statistics
        if result.geometry.iloc[0].geom_type in ['Polygon', 'MultiPolygon']:
            # Project for accurate calculations
            if result.crs.to_string() != 'EPSG:3857':
                result_proj = result.to_crs('EPSG:3857')
                result['area_m2'] = result_proj.geometry.area
                result['perimeter_m'] = result_proj.geometry.length
            else:
                result['area_m2'] = result.geometry.area
                result['perimeter_m'] = result.geometry.length
            
            result['area_km2'] = result['area_m2'] / 1_000_000
            result['shape_index'] = result['perimeter_m'] / (2 * np.sqrt(np.pi * result['area_m2']))
        
        return result