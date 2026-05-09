from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str
    mock_mode: bool = True
    jira_base_url: str = ""
    jira_user: str = ""
    jira_api_token: str = ""
    snow_base_url: str = ""
    snow_user: str = ""
    snow_password: str = ""
    ms_tenant_id: str = ""
    ms_client_id: str = ""
    ms_client_secret: str = ""
    github_org: str = ""
    github_token: str = ""
    llm_provider: str = "none"
    llm_api_key: str = ""
    azure_openai_endpoint: str = ""
    azure_openai_api_version: str = "2024-02-15-preview"
    azure_openai_deployment: str = "gpt-4o-mini"
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "anthropic.claude-3-haiku-20240307-v1:0"
    
    # Expose uppercase aliases for backward compatibility
    @property
    def MOCK_MODE(self) -> bool:
        return self.mock_mode
    
    @property
    def JIRA_BASE_URL(self) -> str:
        return self.jira_base_url
    
    @property
    def JIRA_USER(self) -> str:
        return self.jira_user
    
    @property
    def JIRA_API_TOKEN(self) -> str:
        return self.jira_api_token
    
    @property
    def SNOW_BASE_URL(self) -> str:
        return self.snow_base_url
    
    @property
    def SNOW_USER(self) -> str:
        return self.snow_user
    
    @property
    def SNOW_PASSWORD(self) -> str:
        return self.snow_password

    class Config:
        env_file = ".env"


settings = Settings()
