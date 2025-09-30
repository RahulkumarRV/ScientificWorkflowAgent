"""
Safety validation for scientific workflows.
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from ..workflows.builder import Workflow
from ..core.config import AgentConfig


@dataclass
class SafetyIssue:
    """A safety issue identified in a workflow."""
    severity: str  # "low", "medium", "high", "critical"
    category: str  # "data_privacy", "resource_usage", "external_access", etc.
    description: str
    step_id: Optional[str] = None
    recommendation: Optional[str] = None


@dataclass
class SafetyValidationResult:
    """Result of safety validation."""
    is_safe: bool
    issues: List[SafetyIssue]
    warnings: List[SafetyIssue]
    recommendations: List[str]


class SafetyValidator:
    """Validator for ensuring workflow safety and compliance."""
    
    def __init__(self, config: AgentConfig):
        """Initialize the safety validator."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Define safety rules
        self.safety_rules = {
            "max_external_api_calls": 50,
            "max_data_size_mb": 1000,
            "allowed_file_operations": ["read"],
            "blocked_domains": ["localhost", "internal"],
            "max_execution_time": 3600,  # 1 hour
            "require_data_validation": True
        }
    
    async def validate_workflow(self, workflow: Workflow) -> SafetyValidationResult:
        """
        Validate a workflow for safety issues.
        
        Args:
            workflow: The workflow to validate
            
        Returns:
            Safety validation result
        """
        issues = []
        warnings = []
        recommendations = []
        
        # Check workflow metadata
        issues.extend(self._validate_metadata(workflow))
        
        # Check each step
        for step in workflow.steps:
            step_issues = self._validate_step(step)
            issues.extend(step_issues)
        
        # Check overall workflow characteristics
        workflow_issues = self._validate_workflow_structure(workflow)
        issues.extend(workflow_issues)
        
        # Separate critical issues from warnings
        critical_issues = [issue for issue in issues if issue.severity in ["high", "critical"]]
        warning_issues = [issue for issue in issues if issue.severity in ["low", "medium"]]
        
        # Generate recommendations
        recommendations = self._generate_recommendations(issues)
        
        is_safe = len(critical_issues) == 0
        
        return SafetyValidationResult(
            is_safe=is_safe,
            issues=critical_issues,
            warnings=warning_issues,
            recommendations=recommendations
        )
    
    def _validate_metadata(self, workflow: Workflow) -> List[SafetyIssue]:
        """Validate workflow metadata."""
        issues = []
        
        # Check for missing description
        if not workflow.metadata.description or len(workflow.metadata.description) < 10:
            issues.append(SafetyIssue(
                severity="low",
                category="documentation",
                description="Workflow lacks adequate description",
                recommendation="Add detailed description of workflow purpose and expected outcomes"
            ))
        
        # Check estimated runtime
        if workflow.metadata.estimated_runtime and workflow.metadata.estimated_runtime > self.safety_rules["max_execution_time"]:
            issues.append(SafetyIssue(
                severity="medium",
                category="resource_usage",
                description=f"Estimated runtime ({workflow.metadata.estimated_runtime}s) exceeds maximum ({self.safety_rules['max_execution_time']}s)",
                recommendation="Consider breaking workflow into smaller parts or optimizing steps"
            ))
        
        return issues
    
    def _validate_step(self, step) -> List[SafetyIssue]:
        """Validate a single workflow step."""
        issues = []
        
        # Check for external API usage
        external_api_tools = [
            "google_places_search", 
            "core_stack_watershed_data",
            "species_recommendation"
        ]
        
        if step.tool_name in external_api_tools:
            # Check API parameters
            if "api_key" in step.parameters:
                issues.append(SafetyIssue(
                    severity="high",
                    category="data_privacy",
                    description=f"API key found in step parameters for {step.tool_name}",
                    step_id=step.id,
                    recommendation="Use environment variables or secure key management"
                ))
            
            # Check for data privacy concerns
            if any(param in step.parameters for param in ["personal_data", "sensitive_location"]):
                issues.append(SafetyIssue(
                    severity="medium",
                    category="data_privacy",
                    description=f"Potential sensitive data in step {step.id}",
                    step_id=step.id,
                    recommendation="Ensure data anonymization and compliance with privacy regulations"
                ))
        
        # Check for file operations
        if "file" in step.parameters or "path" in step.parameters:
            issues.append(SafetyIssue(
                severity="medium",
                category="file_access",
                description=f"File system access in step {step.id}",
                step_id=step.id,
                recommendation="Validate file paths and restrict access to safe directories"
            ))
        
        # Check for network access
        if any(param in step.parameters for param in ["url", "endpoint", "host"]):
            url = step.parameters.get("url") or step.parameters.get("endpoint") or step.parameters.get("host", "")
            
            if any(blocked in url.lower() for blocked in self.safety_rules["blocked_domains"]):
                issues.append(SafetyIssue(
                    severity="high",
                    category="network_security",
                    description=f"Access to blocked domain in step {step.id}",
                    step_id=step.id,
                    recommendation="Use only approved external services"
                ))
        
        return issues
    
    def _validate_workflow_structure(self, workflow: Workflow) -> List[SafetyIssue]:
        """Validate overall workflow structure.""" 
        issues = []
        
        # Check workflow complexity
        if len(workflow.steps) > 20:
            issues.append(SafetyIssue(
                severity="medium",
                category="complexity",
                description=f"Workflow has {len(workflow.steps)} steps, which may be overly complex",
                recommendation="Consider breaking into smaller, more manageable workflows"
            ))
        
        # Check for data validation steps
        has_validation = any("validation" in step.tool_name.lower() for step in workflow.steps)
        if not has_validation and self.safety_rules["require_data_validation"]:
            issues.append(SafetyIssue(
                severity="medium",
                category="data_quality",
                description="Workflow lacks data validation steps",
                recommendation="Add data quality validation before analysis steps"
            ))
        
        # Check for proper error handling
        has_error_handling = any("error" in step.description.lower() for step in workflow.steps)
        if not has_error_handling:
            issues.append(SafetyIssue(
                severity="low",
                category="error_handling",
                description="Workflow may lack proper error handling",
                recommendation="Add error handling and recovery mechanisms"
            ))
        
        return issues
    
    def _generate_recommendations(self, issues: List[SafetyIssue]) -> List[str]:
        """Generate general recommendations based on identified issues."""
        recommendations = []
        
        # Extract unique recommendations from issues
        issue_recommendations = [issue.recommendation for issue in issues if issue.recommendation]
        recommendations.extend(list(set(issue_recommendations)))
        
        # Add general recommendations based on issue categories
        categories = [issue.category for issue in issues]
        
        if "data_privacy" in categories:
            recommendations.append("Implement data anonymization and privacy protection measures")
        
        if "network_security" in categories:
            recommendations.append("Use secure communication protocols and validate external endpoints")
        
        if "resource_usage" in categories:
            recommendations.append("Monitor resource consumption and implement usage limits")
        
        return recommendations
    
    def get_safety_guidelines(self) -> Dict[str, Any]:
        """Get current safety guidelines and rules."""
        return {
            "rules": self.safety_rules,
            "guidelines": {
                "data_handling": [
                    "Always validate input data quality and format",
                    "Implement proper error handling for data operations",
                    "Use appropriate data types and avoid memory leaks"
                ],
                "external_apis": [
                    "Store API keys securely in environment variables",
                    "Implement rate limiting and retry logic",
                    "Validate API responses before processing"
                ],
                "security": [
                    "Avoid hardcoding sensitive information",
                    "Use secure communication protocols",
                    "Validate all external inputs"
                ],
                "performance": [
                    "Monitor execution time and resource usage",
                    "Use caching for frequently accessed data",
                    "Implement parallel processing where appropriate"
                ]
            }
        }