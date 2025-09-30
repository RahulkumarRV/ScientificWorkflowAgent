"""
Visualization tools for creating maps and charts.
"""

import logging
from typing import Dict, List, Any, Optional
import pandas as pd
import geopandas as gpd
import folium
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.offline import plot
import base64
import io


class MapVisualizer:
    """Tool for creating interactive maps."""
    
    def __init__(self):
        """Initialize the map visualizer."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute map visualization.
        
        Args:
            parameters: Tool parameters including data and map configuration
            
        Returns:
            Tool execution results with map visualization
        """
        try:
            data = parameters.get("data")
            map_type = parameters.get("map_type", "basic")
            center_location = parameters.get("center", [19.0760, 72.8777])  # Default: Mumbai
            zoom_start = parameters.get("zoom_start", 8)
            include_legend = parameters.get("include_legend", True)
            color_column = parameters.get("color_column")
            
            if data is None:
                return {
                    "success": False,
                    "error": "Data parameter is required"
                }
            
            # Create the map based on type
            if map_type == "interactive":
                map_result = self._create_interactive_map(
                    data, center_location, zoom_start, color_column, include_legend
                )
            elif map_type == "choropleth":
                map_result = self._create_choropleth_map(
                    data, center_location, zoom_start, color_column
                )
            elif map_type == "point":
                map_result = self._create_point_map(
                    data, center_location, zoom_start, color_column
                )
            else:
                map_result = self._create_basic_map(
                    data, center_location, zoom_start
                )
            
            return {
                "success": True,
                "data": map_result,
                "metadata": {
                    "map_type": map_type,
                    "center": center_location,
                    "zoom": zoom_start,
                    "features_count": len(data) if hasattr(data, '__len__') else 1
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in map visualization: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_interactive_map(self, data: Any, center: List[float], zoom: int, 
                              color_column: str, include_legend: bool) -> Dict[str, Any]:
        """Create an interactive folium map."""
        # Create base map
        m = folium.Map(location=center, zoom_start=zoom)
        
        # Add data to map
        if isinstance(data, gpd.GeoDataFrame):
            # Add GeoDataFrame to map
            if color_column and color_column in data.columns:
                # Choropleth-style coloring
                folium.Choropleth(
                    geo_data=data,
                    data=data,
                    columns=['index', color_column],
                    key_on='feature.id',
                    fill_color='YlOrRd',
                    fill_opacity=0.7,
                    line_opacity=0.2,
                    legend_name=color_column
                ).add_to(m)
            else:
                # Simple geometry display
                folium.GeoJson(
                    data,
                    style_function=lambda x: {
                        'fillColor': 'blue',
                        'color': 'black',
                        'weight': 2,
                        'fillOpacity': 0.5,
                    }
                ).add_to(m)
        
        elif isinstance(data, pd.DataFrame) and 'latitude' in data.columns and 'longitude' in data.columns:
            # Point data
            for idx, row in data.iterrows():
                popup_text = f"Point {idx}"
                if 'name' in row:
                    popup_text = row['name']
                
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=popup_text,
                    tooltip=popup_text
                ).add_to(m)
        
        # Save map to HTML string
        map_html = m._repr_html_()
        
        return {
            "map_object": m,
            "html": map_html,
            "center": center,
            "zoom": zoom
        }
    
    def _create_choropleth_map(self, data: Any, center: List[float], zoom: int, 
                             color_column: str) -> Dict[str, Any]:
        """Create a choropleth map."""
        if not isinstance(data, gpd.GeoDataFrame):
            raise ValueError("Choropleth maps require GeoDataFrame input")
        
        if not color_column or color_column not in data.columns:
            raise ValueError("Color column must be specified for choropleth maps")
        
        m = folium.Map(location=center, zoom_start=zoom)
        
        # Create choropleth
        folium.Choropleth(
            geo_data=data,
            data=data,
            columns=['index', color_column],
            key_on='feature.id',
            fill_color='YlOrRd',
            fill_opacity=0.7,
            line_opacity=0.2,
            legend_name=color_column
        ).add_to(m)
        
        # Add tooltips
        folium.GeoJson(
            data,
            style_function=lambda x: {
                'fillColor': 'transparent',
                'color': 'black',
                'weight': 1,
                'fillOpacity': 0,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=[color_column],
                aliases=[color_column],
                localize=True
            )
        ).add_to(m)
        
        map_html = m._repr_html_()
        
        return {
            "map_object": m,
            "html": map_html,
            "color_column": color_column
        }
    
    def _create_point_map(self, data: Any, center: List[float], zoom: int, 
                         color_column: str) -> Dict[str, Any]:
        """Create a point map."""
        m = folium.Map(location=center, zoom_start=zoom)
        
        if isinstance(data, gpd.GeoDataFrame):
            # Extract point coordinates
            for idx, row in data.iterrows():
                if row.geometry.geom_type == 'Point':
                    lat, lon = row.geometry.y, row.geometry.x
                    
                    # Determine marker color
                    if color_column and color_column in data.columns:
                        value = row[color_column]
                        color = self._value_to_color(value, data[color_column].min(), data[color_column].max())
                    else:
                        color = 'blue'
                    
                    popup_text = f"Feature {idx}"
                    if 'name' in row:
                        popup_text = row['name']
                    
                    folium.CircleMarker(
                        location=[lat, lon],
                        radius=8,
                        popup=popup_text,
                        color=color,
                        fill=True,
                        fillColor=color
                    ).add_to(m)
        
        map_html = m._repr_html_()
        
        return {
            "map_object": m,
            "html": map_html
        }
    
    def _create_basic_map(self, data: Any, center: List[float], zoom: int) -> Dict[str, Any]:
        """Create a basic map with data overlay."""
        m = folium.Map(location=center, zoom_start=zoom)
        
        # Add a simple marker at center
        folium.Marker(
            location=center,
            popup="Analysis Location",
            tooltip="Data Analysis Area"
        ).add_to(m)
        
        map_html = m._repr_html_()
        
        return {
            "map_object": m,
            "html": map_html
        }
    
    def _value_to_color(self, value: float, min_val: float, max_val: float) -> str:
        """Convert a value to a color based on range."""
        if max_val == min_val:
            return 'blue'
        
        # Normalize value to 0-1 range
        normalized = (value - min_val) / (max_val - min_val)
        
        # Simple color mapping
        if normalized < 0.33:
            return 'green'
        elif normalized < 0.67:
            return 'yellow'
        else:
            return 'red'


class ChartVisualizer:
    """Tool for creating statistical charts and plots."""
    
    def __init__(self):
        """Initialize the chart visualizer."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute chart visualization.
        
        Args:
            parameters: Tool parameters including data and chart configuration
            
        Returns:
            Tool execution results with chart visualization
        """
        try:
            data = parameters.get("data")
            chart_type = parameters.get("chart_type", "bar")
            x_column = parameters.get("x_column")
            y_column = parameters.get("y_column")
            title = parameters.get("title", "Data Visualization")
            
            if data is None:
                return {
                    "success": False,
                    "error": "Data parameter is required"
                }
            
            # Convert to DataFrame if needed
            if isinstance(data, gpd.GeoDataFrame):
                df = pd.DataFrame(data.drop(columns=['geometry']))
            elif hasattr(data, 'to_dict'):
                df = pd.DataFrame(data.to_dict())
            else:
                df = pd.DataFrame(data)
            
            # Create chart based on type
            if chart_type == "bar":
                chart_result = self._create_bar_chart(df, x_column, y_column, title)
            elif chart_type == "scatter":
                chart_result = self._create_scatter_plot(df, x_column, y_column, title)
            elif chart_type == "line":
                chart_result = self._create_line_chart(df, x_column, y_column, title)
            elif chart_type == "histogram":
                chart_result = self._create_histogram(df, x_column, title)
            elif chart_type == "box":
                chart_result = self._create_box_plot(df, x_column, y_column, title)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported chart type: {chart_type}"
                }
            
            return {
                "success": True,
                "data": chart_result,
                "metadata": {
                    "chart_type": chart_type,
                    "title": title,
                    "data_shape": df.shape
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in chart visualization: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_bar_chart(self, df: pd.DataFrame, x_col: str, y_col: str, title: str) -> Dict[str, Any]:
        """Create a bar chart."""
        if not x_col:
            x_col = df.columns[0] if len(df.columns) > 0 else 'index'
        if not y_col:
            numeric_cols = df.select_dtypes(include=['number']).columns
            y_col = numeric_cols[0] if len(numeric_cols) > 0 else df.columns[1] if len(df.columns) > 1 else 'value'
        
        # Create plotly bar chart
        fig = px.bar(df, x=x_col, y=y_col, title=title)
        
        # Convert to HTML
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        return {
            "figure": fig,
            "html": html_str,
            "chart_type": "bar"
        }
    
    def _create_scatter_plot(self, df: pd.DataFrame, x_col: str, y_col: str, title: str) -> Dict[str, Any]:
        """Create a scatter plot."""
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if not x_col and len(numeric_cols) > 0:
            x_col = numeric_cols[0]
        if not y_col and len(numeric_cols) > 1:
            y_col = numeric_cols[1]
        
        if not x_col or not y_col:
            raise ValueError("Need at least 2 numeric columns for scatter plot")
        
        fig = px.scatter(df, x=x_col, y=y_col, title=title)
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        return {
            "figure": fig,
            "html": html_str,
            "chart_type": "scatter"
        }
    
    def _create_line_chart(self, df: pd.DataFrame, x_col: str, y_col: str, title: str) -> Dict[str, Any]:
        """Create a line chart."""
        if not x_col:
            x_col = df.columns[0]
        if not y_col:
            numeric_cols = df.select_dtypes(include=['number']).columns
            y_col = numeric_cols[0] if len(numeric_cols) > 0 else df.columns[1]
        
        fig = px.line(df, x=x_col, y=y_col, title=title)
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        return {
            "figure": fig,
            "html": html_str,
            "chart_type": "line"
        }
    
    def _create_histogram(self, df: pd.DataFrame, x_col: str, title: str) -> Dict[str, Any]:
        """Create a histogram."""
        if not x_col:
            numeric_cols = df.select_dtypes(include=['number']).columns
            x_col = numeric_cols[0] if len(numeric_cols) > 0 else df.columns[0]
        
        fig = px.histogram(df, x=x_col, title=title)
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        return {
            "figure": fig,
            "html": html_str,
            "chart_type": "histogram"
        }
    
    def _create_box_plot(self, df: pd.DataFrame, x_col: str, y_col: str, title: str) -> Dict[str, Any]:
        """Create a box plot."""
        if not y_col:
            numeric_cols = df.select_dtypes(include=['number']).columns
            y_col = numeric_cols[0] if len(numeric_cols) > 0 else df.columns[0]
        
        if x_col:
            fig = px.box(df, x=x_col, y=y_col, title=title)
        else:
            fig = px.box(df, y=y_col, title=title)
        
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        return {
            "figure": fig,
            "html": html_str,
            "chart_type": "box"
        }