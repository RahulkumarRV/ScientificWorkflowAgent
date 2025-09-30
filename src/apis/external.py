"""
External API integrations for additional data sources.

This module provides integration with external APIs like Google Places,
weather services, species databases, and other relevant data sources.
"""

import asyncio
import aiohttp
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
import logging

from ..core.config import APIConfig


@dataclass
class PlaceResult:
    """Result from a places search."""
    name: str
    address: str
    location: Point
    place_type: str
    rating: Optional[float] = None
    price_level: Optional[int] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    place_id: Optional[str] = None


class GooglePlacesAPI:
    """Client for Google Places API."""
    
    def __init__(self, api_key: str):
        """Initialize Google Places API client."""
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        self.logger = logging.getLogger(__name__)
    
    async def nearby_search(self, 
                          location: Tuple[float, float],
                          radius: int = 5000,
                          keyword: str = None,
                          place_type: str = None) -> List[PlaceResult]:
        """
        Search for nearby places.
        
        Args:
            location: (lat, lng) tuple
            radius: Search radius in meters
            keyword: Search keyword
            place_type: Type of place to search for
            
        Returns:
            List of PlaceResult objects
        """
        url = f"{self.base_url}/nearbysearch/json"
        params = {
            "location": f"{location[0]},{location[1]}",
            "radius": radius,
            "key": self.api_key
        }
        
        if keyword:
            params["keyword"] = keyword
        if place_type:
            params["type"] = place_type
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        self.logger.error(f"Google Places API error: {data.get('status')}")
                        return []
                    
                    results = []
                    for place in data.get("results", []):
                        result = PlaceResult(
                            name=place.get("name", ""),
                            address=place.get("vicinity", ""),
                            location=Point(
                                place["geometry"]["location"]["lng"],
                                place["geometry"]["location"]["lat"]
                            ),
                            place_type=place.get("types", [""])[0],
                            rating=place.get("rating"),
                            price_level=place.get("price_level"),
                            place_id=place.get("place_id")
                        )
                        results.append(result)
                    
                    return results
        
        except Exception as e:
            self.logger.error(f"Error in Google Places search: {str(e)}")
            return []
    
    async def text_search(self, 
                         query: str,
                         location: Optional[Tuple[float, float]] = None,
                         radius: Optional[int] = None) -> List[PlaceResult]:
        """
        Search for places using text query.
        
        Args:
            query: Text search query
            location: Optional center location (lat, lng)
            radius: Optional search radius in meters
            
        Returns:
            List of PlaceResult objects
        """
        url = f"{self.base_url}/textsearch/json"
        params = {
            "query": query,
            "key": self.api_key
        }
        
        if location:
            params["location"] = f"{location[0]},{location[1]}"
        if radius:
            params["radius"] = radius
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()
                    
                    if data.get("status") != "OK":
                        self.logger.error(f"Google Places API error: {data.get('status')}")
                        return []
                    
                    results = []
                    for place in data.get("results", []):
                        result = PlaceResult(
                            name=place.get("name", ""),
                            address=place.get("formatted_address", ""),
                            location=Point(
                                place["geometry"]["location"]["lng"],
                                place["geometry"]["location"]["lat"]
                            ),
                            place_type=place.get("types", [""])[0],
                            rating=place.get("rating"),
                            price_level=place.get("price_level"),
                            place_id=place.get("place_id")
                        )
                        results.append(result)
                    
                    return results
        
        except Exception as e:
            self.logger.error(f"Error in Google Places text search: {str(e)}")
            return []


class EcoregionsTreeFinderAPI:
    """Client for EcoregionsTreeFinder database."""
    
    def __init__(self, base_url: str = "https://api.ecoregions-treefinder.org"):
        """Initialize EcoregionsTreeFinder API client."""
        self.base_url = base_url
        self.logger = logging.getLogger(__name__)
    
    async def get_native_species(self, 
                               location: Tuple[float, float],
                               ecoregion: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get native tree species for a location.
        
        Args:
            location: (lat, lng) tuple
            ecoregion: Optional ecoregion identifier
            
        Returns:
            List of native species information
        """
        url = f"{self.base_url}/species/native"
        params = {
            "lat": location[0],
            "lng": location[1]
        }
        
        if ecoregion:
            params["ecoregion"] = ecoregion
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("species", [])
                    else:
                        self.logger.error(f"EcoregionsTreeFinder API error: {response.status}")
                        return []
        
        except Exception as e:
            self.logger.error(f"Error in EcoregionsTreeFinder API: {str(e)}")
            return []
    
    async def get_restoration_recommendations(self, 
                                            location: Tuple[float, float],
                                            site_conditions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get tree species recommendations for restoration.
        
        Args:
            location: (lat, lng) tuple
            site_conditions: Site condition parameters
            
        Returns:
            List of recommended species for restoration
        """
        url = f"{self.base_url}/restoration/recommendations"
        data = {
            "location": {"lat": location[0], "lng": location[1]},
            "site_conditions": site_conditions
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("recommendations", [])
                    else:
                        self.logger.error(f"EcoregionsTreeFinder API error: {response.status}")
                        return []
        
        except Exception as e:
            self.logger.error(f"Error in restoration recommendations: {str(e)}")
            return []


class WeatherAPI:
    """Client for weather data APIs."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize weather API client."""
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.logger = logging.getLogger(__name__)
    
    async def get_current_weather(self, location: Tuple[float, float]) -> Dict[str, Any]:
        """Get current weather for a location."""
        if not self.api_key:
            self.logger.warning("Weather API key not configured")
            return {}
        
        url = f"{self.base_url}/weather"
        params = {
            "lat": location[0],
            "lon": location[1],
            "appid": self.api_key,
            "units": "metric"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        self.logger.error(f"Weather API error: {response.status}")
                        return {}
        
        except Exception as e:
            self.logger.error(f"Error fetching weather data: {str(e)}")
            return {}


class ExternalAPIManager:
    """Manager for all external API integrations."""
    
    def __init__(self, config: APIConfig):
        """Initialize external API manager."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize API clients
        self.google_places = None
        if config.google_places_api_key:
            self.google_places = GooglePlacesAPI(config.google_places_api_key)
        
        self.ecoregions = EcoregionsTreeFinderAPI()
        self.weather = WeatherAPI()  # Will need separate config for weather API
    
    async def search_places(self, 
                          query: str,
                          location: Tuple[float, float],
                          radius: int = 5000,
                          place_type: Optional[str] = None) -> gpd.GeoDataFrame:
        """
        Search for places and return as GeoDataFrame.
        
        Args:
            query: Search query (e.g., "fertilizer shop")
            location: Center location (lat, lng)
            radius: Search radius in meters
            place_type: Optional place type filter
            
        Returns:
            GeoDataFrame with place results
        """
        if not self.google_places:
            self.logger.error("Google Places API not configured")
            return gpd.GeoDataFrame()
        
        try:
            # Try both nearby search and text search for better coverage
            nearby_results = await self.google_places.nearby_search(
                location=location,
                radius=radius,
                keyword=query,
                place_type=place_type
            )
            
            text_results = await self.google_places.text_search(
                query=f"{query} near {location[0]},{location[1]}",
                location=location,
                radius=radius
            )
            
            # Combine and deduplicate results
            all_results = nearby_results + text_results
            seen_places = set()
            unique_results = []
            
            for result in all_results:
                if result.place_id and result.place_id not in seen_places:
                    seen_places.add(result.place_id)
                    unique_results.append(result)
                elif not result.place_id:  # No place_id, check by name and location
                    key = (result.name, result.location.x, result.location.y)
                    if key not in seen_places:
                        seen_places.add(key)
                        unique_results.append(result)
            
            # Convert to GeoDataFrame
            if unique_results:
                data = []
                geometries = []
                
                for result in unique_results:
                    data.append({
                        "name": result.name,
                        "address": result.address,
                        "place_type": result.place_type,
                        "rating": result.rating,
                        "price_level": result.price_level,
                        "phone": result.phone,
                        "website": result.website,
                        "place_id": result.place_id
                    })
                    geometries.append(result.location)
                
                gdf = gpd.GeoDataFrame(data, geometry=geometries, crs="EPSG:4326")
                return gdf
            else:
                return gpd.GeoDataFrame()
        
        except Exception as e:
            self.logger.error(f"Error searching places: {str(e)}")
            return gpd.GeoDataFrame()
    
    async def get_restoration_species(self, 
                                    location: Tuple[float, float],
                                    site_conditions: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Get native species recommendations for forest restoration.
        
        Args:
            location: Location coordinates
            site_conditions: Site condition parameters
            
        Returns:
            DataFrame with species recommendations
        """
        try:
            if site_conditions:
                species_data = await self.ecoregions.get_restoration_recommendations(
                    location, site_conditions
                )
            else:
                species_data = await self.ecoregions.get_native_species(location)
            
            if species_data:
                return pd.DataFrame(species_data)
            else:
                return pd.DataFrame()
        
        except Exception as e:
            self.logger.error(f"Error getting restoration species: {str(e)}")
            return pd.DataFrame()
    
    async def enrich_with_weather(self, locations: List[Tuple[float, float]]) -> pd.DataFrame:
        """
        Enrich locations with current weather data.
        
        Args:
            locations: List of (lat, lng) tuples
            
        Returns:
            DataFrame with weather data for each location
        """
        weather_data = []
        
        for i, location in enumerate(locations):
            try:
                weather = await self.weather.get_current_weather(location)
                
                weather_info = {
                    "location_id": i,
                    "lat": location[0],
                    "lng": location[1],
                    "temperature": weather.get("main", {}).get("temp"),
                    "humidity": weather.get("main", {}).get("humidity"),
                    "precipitation": weather.get("rain", {}).get("1h", 0),
                    "weather_condition": weather.get("weather", [{}])[0].get("main"),
                    "weather_description": weather.get("weather", [{}])[0].get("description")
                }
                
                weather_data.append(weather_info)
                
            except Exception as e:
                self.logger.error(f"Error getting weather for location {location}: {str(e)}")
                continue
        
        return pd.DataFrame(weather_data)


class GooglePlacesTool:
    """Tool wrapper for Google Places API."""
    
    def __init__(self, api_manager: ExternalAPIManager):
        """Initialize the tool with external API manager."""
        self.api_manager = api_manager
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the Google Places search tool.
        
        Args:
            parameters: Tool parameters including query, location, and radius
            
        Returns:
            Tool execution results
        """
        query = parameters.get("query")
        location = parameters.get("location")
        radius = parameters.get("radius", 5000)
        place_type = parameters.get("place_type")
        
        if not query:
            return {
                "success": False,
                "error": "Query parameter is required"
            }
        
        if not location:
            return {
                "success": False,
                "error": "Location parameter is required"
            }
        
        # Handle different location formats
        if isinstance(location, dict):
            if "lat" in location and "lng" in location:
                location = (location["lat"], location["lng"])
            elif "latitude" in location and "longitude" in location:
                location = (location["latitude"], location["longitude"])
            else:
                return {
                    "success": False,
                    "error": "Invalid location format"
                }
        
        try:
            gdf = await self.api_manager.search_places(
                query=query,
                location=location,
                radius=radius,
                place_type=place_type
            )
            
            return {
                "success": True,
                "data": gdf,
                "metadata": {
                    "query": query,
                    "location": location,
                    "radius": radius,
                    "total_results": len(gdf)
                }
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class SpeciesRecommendationTool:
    """Tool wrapper for species recommendation API."""
    
    def __init__(self, api_manager: ExternalAPIManager):
        """Initialize the tool with external API manager."""
        self.api_manager = api_manager
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the species recommendation tool.
        
        Args:
            parameters: Tool parameters including location and site conditions
            
        Returns:
            Tool execution results
        """
        location = parameters.get("location")
        site_conditions = parameters.get("site_conditions", {})
        
        if not location:
            return {
                "success": False,
                "error": "Location parameter is required"
            }
        
        # Handle different location formats
        if isinstance(location, dict):
            if "lat" in location and "lng" in location:
                location = (location["lat"], location["lng"])
            elif "latitude" in location and "longitude" in location:
                location = (location["latitude"], location["longitude"])
            else:
                return {
                    "success": False,
                    "error": "Invalid location format"
                }
        
        try:
            df = await self.api_manager.get_restoration_species(
                location=location,
                site_conditions=site_conditions
            )
            
            return {
                "success": True,
                "data": df,
                "metadata": {
                    "location": location,
                    "site_conditions": site_conditions,
                    "species_count": len(df)
                }
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }