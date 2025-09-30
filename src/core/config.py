"""
Configuration management for the Scientific Workflow Agent.
"""

import os
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class LLMConfig(BaseModel):
    """LLM configuration settings."""
    provider: str = Field(default="openai", description="LLM provider (openai, anthropic)")
    model: str = Field(default="gpt-4-turbo-preview", description="Model name")
    temperature: float = Field(default=0.1, description="Temperature for generation")
    max_tokens: int = Field(default=4000, description="Maximum tokens in response")
    timeout: int = Field(default=30, description="Request timeout in seconds")


class DatabaseConfig(BaseModel):
    """Database configuration settings."""
    url: str = Field(default="postgresql://geo_agent:geo_agent_pass@localhost:5432/geo_agent_db", description="Database URL")
    echo: bool = Field(default=False, description="Echo SQL queries")
    pool_size: int = Field(default=5, description="Connection pool size")
    max_overflow: int = Field(default=10, description="Maximum overflow connections")
    pool_timeout: int = Field(default=30, description="Connection timeout in seconds")
    enable_postgis: bool = Field(default=True, description="Enable PostGIS spatial extensions")


class WorkflowConfig(BaseModel):
    """Workflow execution configuration."""
    max_steps: int = Field(default=20, description="Maximum workflow steps")
    timeout: int = Field(default=3600, description="Workflow timeout in seconds")
    enable_safety_checks: bool = Field(default=True, description="Enable safety validation")
    enable_caching: bool = Field(default=True, description="Enable result caching")
    cache_expiry: int = Field(default=3600, description="Cache expiry in seconds")


class APIConfig(BaseModel):
    """API configuration for external services."""
    core_stack_api_key: Optional[str] = Field(default=None, description="CoRE Stack API key")
    google_places_api_key: Optional[str] = Field(default=None, description="Google Places API key")
    core_stack_base_url: str = Field(default="https://api.core-stack.org", description="CoRE Stack base URL")
    request_timeout: int = Field(default=30, description="API request timeout")
    max_retries: int = Field(default=3, description="Maximum API retries")


class AgentConfig(BaseSettings):
    """Main configuration for the Scientific Workflow Agent."""
    
    # Core settings
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="logs/agent.log", description="Log file path")
    
    # Component configurations
    llm: LLMConfig = Field(default_factory=LLMConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    workflow: WorkflowConfig = Field(default_factory=WorkflowConfig)
    apis: APIConfig = Field(default_factory=APIConfig)
    
    # Metrics and monitoring
    enable_metrics: bool = Field(default=True, description="Enable metrics collection")
    
    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"
        extra = "ignore"  # Ignore extra fields from environment
        
    @classmethod
    def from_env(cls) -> "AgentConfig":
        """Load configuration from environment variables."""
        # Load environment variables manually to avoid validation issues
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        return cls(
            llm=LLMConfig(
                provider=os.getenv("DEFAULT_LLM_PROVIDER", "openai"),
                model=os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview"),
            ),
            apis=APIConfig(
                core_stack_api_key=os.getenv("CORE_STACK_API_KEY"),
                google_places_api_key=os.getenv("GOOGLE_PLACES_API_KEY"),
            ),
            database=DatabaseConfig(
                url=os.getenv("DATABASE_URL", "postgresql://geo_agent:geo_agent_pass@localhost:5432/geo_agent_db"),
                pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
                max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
                pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "30")),
                enable_postgis=os.getenv("ENABLE_POSTGIS", "true").lower() == "true",
            ),
            workflow=WorkflowConfig(
                max_steps=int(os.getenv("MAX_WORKFLOW_STEPS", "20")),
                timeout=int(os.getenv("WORKFLOW_TIMEOUT", "3600")),
                enable_safety_checks=os.getenv("ENABLE_SAFETY_CHECKS", "true").lower() == "true",
                enable_caching=os.getenv("ENABLE_CACHING", "true").lower() == "true",
                cache_expiry=int(os.getenv("CACHE_EXPIRY", "3600")),
            ),
            debug=os.getenv("DEBUG", "false").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=os.getenv("LOG_FILE", "logs/agent.log"),
            enable_metrics=os.getenv("ENABLE_METRICS", "true").lower() == "true",
        )
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration as dictionary."""
        return {
            "provider": self.llm.provider,
            "model": self.llm.model,
            "temperature": self.llm.temperature,
            "max_tokens": self.llm.max_tokens,
            "timeout": self.llm.timeout,
        }
    
    def validate_api_keys(self) -> Dict[str, bool]:
        """Validate that required API keys are present."""
        return {
            "core_stack": self.apis.core_stack_api_key is not None,
            "google_places": self.apis.google_places_api_key is not None,
            "openai": os.getenv("OPENAI_API_KEY") is not None,
            "anthropic": os.getenv("ANTHROPIC_API_KEY") is not None,
        }