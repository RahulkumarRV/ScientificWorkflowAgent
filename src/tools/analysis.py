"""
Analysis tools for statistical operations and result synthesis.
"""

import logging
from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np
from scipy import stats
import json


class StatisticalAnalysisTool:
    """Tool for statistical analysis operations."""
    
    def __init__(self):
        """Initialize the statistical analysis tool."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute statistical analysis.
        
        Args:
            parameters: Tool parameters including data and analysis_type
            
        Returns:
            Tool execution results with statistical analysis
        """
        try:
            data = parameters.get("data")
            analysis_type = parameters.get("analysis_type", "summary")
            
            if data is None:
                return {
                    "success": False,
                    "error": "Data parameter is required"
                }
            
            # Convert to DataFrame if needed
            if isinstance(data, dict):
                df = pd.DataFrame(data)
            elif hasattr(data, 'to_dict'):
                df = pd.DataFrame(data.to_dict())
            else:
                df = pd.DataFrame(data)
            
            if df.empty:
                return {
                    "success": False,
                    "error": "Input data is empty"
                }
            
            # Perform analysis based on type
            if analysis_type == "summary":
                result = self._summary_statistics(df)
            elif analysis_type == "ranking":
                result = self._ranking_analysis(df, parameters)
            elif analysis_type == "correlation":
                result = self._correlation_analysis(df)
            elif analysis_type == "clustering":
                result = self._clustering_analysis(df, parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported analysis type: {analysis_type}"
                }
            
            return {
                "success": True,
                "data": result,
                "metadata": {
                    "analysis_type": analysis_type,
                    "input_shape": df.shape,
                    "numeric_columns": list(df.select_dtypes(include=[np.number]).columns)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in statistical analysis: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _summary_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate summary statistics."""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            return pd.DataFrame({"message": ["No numeric columns found"]})
        
        summary = numeric_df.describe()
        
        # Add additional statistics
        summary.loc['median'] = numeric_df.median()
        summary.loc['mode'] = numeric_df.mode().iloc[0] if not numeric_df.mode().empty else np.nan
        summary.loc['skewness'] = numeric_df.skew()
        summary.loc['kurtosis'] = numeric_df.kurtosis()
        
        return summary
    
    def _ranking_analysis(self, df: pd.DataFrame, parameters: Dict[str, Any]) -> pd.DataFrame:
        """Perform ranking analysis."""
        rank_column = parameters.get("rank_by")
        ascending = parameters.get("ascending", False)
        
        # If no specific column specified, use the first numeric column
        if not rank_column:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                rank_column = numeric_cols[0]
            else:
                return df
        
        if rank_column not in df.columns:
            return df
        
        # Create ranking
        result = df.copy()
        result['rank'] = result[rank_column].rank(ascending=ascending, method='dense')
        result = result.sort_values('rank')
        
        # Add percentile ranks
        result['percentile_rank'] = result[rank_column].rank(pct=True) * 100
        
        return result
    
    def _correlation_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """Perform correlation analysis."""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            return pd.DataFrame({"message": ["Need at least 2 numeric columns for correlation"]})
        
        correlation_matrix = numeric_df.corr()
        return correlation_matrix
    
    def _clustering_analysis(self, df: pd.DataFrame, parameters: Dict[str, Any]) -> pd.DataFrame:
        """Perform basic clustering analysis."""
        # Simplified clustering using quantiles
        n_clusters = parameters.get("n_clusters", 3)
        cluster_column = parameters.get("cluster_by")
        
        numeric_df = df.select_dtypes(include=[np.number])
        
        if cluster_column and cluster_column in numeric_df.columns:
            # Cluster based on specific column
            result = df.copy()
            result['cluster'] = pd.qcut(df[cluster_column], q=n_clusters, labels=False, duplicates='drop')
        else:
            # Simple clustering based on first numeric column
            if not numeric_df.empty:
                result = df.copy()
                first_col = numeric_df.columns[0]
                result['cluster'] = pd.qcut(df[first_col], q=n_clusters, labels=False, duplicates='drop')
            else:
                result = df.copy()
                result['cluster'] = 0
        
        return result


class ResultsSynthesizer:
    """Tool for synthesizing analysis results and generating insights."""
    
    def __init__(self):
        """Initialize the results synthesizer."""
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute results synthesis.
        
        Args:
            parameters: Tool parameters including input_data and query_intent
            
        Returns:
            Tool execution results with synthesized insights
        """
        try:
            input_data = parameters.get("input_data")
            query_intent = parameters.get("query_intent", "")
            output_format = parameters.get("output_format", "summary")
            
            if input_data is None:
                return {
                    "success": False,
                    "error": "Input data parameter is required"
                }
            
            # Process the input data
            insights = self._generate_insights(input_data, query_intent)
            
            if output_format == "report":
                result = self._format_as_report(insights, query_intent)
            elif output_format == "summary":
                result = self._format_as_summary(insights)
            else:
                result = insights
            
            return {
                "success": True,
                "data": result,
                "metadata": {
                    "query_intent": query_intent,
                    "output_format": output_format,
                    "insights_count": len(insights.get("findings", []))
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in results synthesis: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_insights(self, data: Any, query_intent: str) -> Dict[str, Any]:
        """Generate insights from analysis results."""
        insights = {
            "findings": [],
            "patterns": [],
            "recommendations": [],
            "data_quality": {},
            "statistical_summary": {}
        }
        
        # Convert data to analyzable format
        if hasattr(data, 'to_dict'):
            data_dict = data.to_dict()
        elif isinstance(data, dict):
            data_dict = data
        else:
            data_dict = {"results": str(data)}
        
        # Analyze data characteristics
        if isinstance(data, pd.DataFrame):
            insights["data_quality"] = {
                "total_records": len(data),
                "missing_values": data.isnull().sum().to_dict(),
                "data_types": data.dtypes.to_dict()
            }
            
            # Generate statistical insights for numeric columns
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                insights["statistical_summary"] = data[numeric_cols].describe().to_dict()
                
                # Generate findings based on patterns
                for col in numeric_cols:
                    col_data = data[col].dropna()
                    if len(col_data) > 0:
                        if col_data.std() > col_data.mean():
                            insights["findings"].append(f"High variability detected in {col}")
                        
                        # Check for outliers
                        q75, q25 = np.percentile(col_data, [75, 25])
                        iqr = q75 - q25
                        outliers = col_data[(col_data < q25 - 1.5*iqr) | (col_data > q75 + 1.5*iqr)]
                        if len(outliers) > 0:
                            insights["findings"].append(f"Found {len(outliers)} outliers in {col}")
        
        # Generate contextual recommendations based on query intent
        intent_lower = query_intent.lower()
        if "accessibility" in intent_lower:
            insights["recommendations"].extend([
                "Consider transportation infrastructure improvements",
                "Analyze seasonal accessibility patterns",
                "Evaluate service distribution equity"
            ])
        elif "restoration" in intent_lower or "forest" in intent_lower:
            insights["recommendations"].extend([
                "Prioritize areas with highest restoration potential",
                "Consider climate change resilience in species selection",
                "Plan for long-term monitoring and maintenance"
            ])
        elif "risk" in intent_lower or "drought" in intent_lower:
            insights["recommendations"].extend([
                "Develop early warning systems",
                "Implement water conservation measures",
                "Create contingency plans for high-risk areas"
            ])
        
        return insights
    
    def _format_as_report(self, insights: Dict[str, Any], query_intent: str) -> Dict[str, Any]:
        """Format insights as a structured report."""
        report = {
            "title": f"Analysis Report: {query_intent}",
            "executive_summary": self._create_executive_summary(insights),
            "key_findings": insights.get("findings", []),
            "data_quality_assessment": insights.get("data_quality", {}),
            "statistical_overview": insights.get("statistical_summary", {}),
            "recommendations": insights.get("recommendations", []),
            "methodology": "Automated analysis using Scientific Workflow Agent",
            "limitations": [
                "Results based on available data and automated analysis",
                "Human expert review recommended for critical decisions",
                "Data quality and completeness may affect results"
            ]
        }
        
        return report
    
    def _format_as_summary(self, insights: Dict[str, Any]) -> Dict[str, Any]:
        """Format insights as a summary."""
        return {
            "summary": self._create_executive_summary(insights),
            "top_findings": insights.get("findings", [])[:5],
            "key_recommendations": insights.get("recommendations", [])[:3],
            "data_overview": {
                "records_analyzed": insights.get("data_quality", {}).get("total_records", "Unknown"),
                "quality_score": self._calculate_quality_score(insights.get("data_quality", {}))
            }
        }
    
    def _create_executive_summary(self, insights: Dict[str, Any]) -> str:
        """Create an executive summary from insights."""
        findings_count = len(insights.get("findings", []))
        recommendations_count = len(insights.get("recommendations", []))
        
        summary = f"Analysis completed with {findings_count} key findings and {recommendations_count} recommendations. "
        
        if insights.get("data_quality", {}).get("total_records"):
            summary += f"Analysis based on {insights['data_quality']['total_records']} records. "
        
        if findings_count > 0:
            summary += f"Primary finding: {insights['findings'][0]}. "
        
        if recommendations_count > 0:
            summary += f"Key recommendation: {insights['recommendations'][0]}."
        
        return summary
    
    def _calculate_quality_score(self, data_quality: Dict[str, Any]) -> float:
        """Calculate a simple data quality score."""
        if not data_quality:
            return 0.0
        
        total_records = data_quality.get("total_records", 0)
        if total_records == 0:
            return 0.0
        
        missing_values = data_quality.get("missing_values", {})
        total_missing = sum(missing_values.values()) if missing_values else 0
        
        # Simple quality score based on completeness
        completeness = 1 - (total_missing / (total_records * len(missing_values)))
        return max(0.0, min(1.0, completeness))