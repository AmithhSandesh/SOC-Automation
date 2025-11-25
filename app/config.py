from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application Settings
    APP_NAME: str = "SOC-Automation"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4

    # Security
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: str
    REDIS_URL: str

    # Elasticsearch
    ELASTICSEARCH_HOST: str = "localhost"
    ELASTICSEARCH_PORT: int = 9200
    ELASTICSEARCH_USERNAME: Optional[str] = None
    ELASTICSEARCH_PASSWORD: Optional[str] = None
    ELASTICSEARCH_USE_SSL: bool = False
    ELASTICSEARCH_INDEX_PREFIX: str = "soc-"

    # Wazuh
    WAZUH_API_URL: str
    WAZUH_API_USERNAME: str
    WAZUH_API_PASSWORD: str
    WAZUH_VERIFY_SSL: bool = False

    # MISP
    MISP_URL: str
    MISP_API_KEY: str
    MISP_VERIFY_SSL: bool = False

    # VirusTotal
    VIRUSTOTAL_API_KEY: str

    # AlienVault OTX
    OTX_API_KEY: str

    # AbuseIPDB
    ABUSEIPDB_API_KEY: str

    # TheHive
    THEHIVE_URL: str
    THEHIVE_API_KEY: str
    THEHIVE_VERIFY_SSL: bool = False

    # Machine Learning
    ML_MODEL_PATH: str = "models/"
    ML_RETRAIN_INTERVAL_HOURS: int = 24
    ANOMALY_THRESHOLD: float = 0.85
    CLASSIFICATION_THRESHOLD: float = 0.75

    # SOAR Settings
    PLAYBOOK_PATH: str = "playbooks/"
    MAX_PLAYBOOK_EXECUTION_TIME: int = 300
    ENABLE_AUTO_RESPONSE: bool = True

    # Correlation Engine
    CORRELATION_WINDOW_SECONDS: int = 300
    CORRELATION_THRESHOLD: int = 3
    ENABLE_REALTIME_CORRELATION: bool = True

    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
