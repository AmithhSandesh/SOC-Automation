from elasticsearch import Elasticsearch
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class ElasticsearchClient:
    """Elasticsearch client for SIEM integration"""
    
    def __init__(self):
        self.client = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Elasticsearch"""
        try:
            # Construct full URL with scheme for Elasticsearch 8.x
            scheme = "https" if settings.ELASTICSEARCH_USE_SSL else "http"
            es_url = f"{scheme}://{settings.ELASTICSEARCH_HOST}:{settings.ELASTICSEARCH_PORT}"
            
            es_config = {
                "hosts": [es_url],
                "verify_certs": settings.ELASTICSEARCH_USE_SSL
            }
            
            if settings.ELASTICSEARCH_USERNAME and settings.ELASTICSEARCH_PASSWORD:
                es_config["basic_auth"] = (
                    settings.ELASTICSEARCH_USERNAME,
                    settings.ELASTICSEARCH_PASSWORD
                )
            
            self.client = Elasticsearch(**es_config)
            
            if self.client.ping():
                logger.info("Successfully connected to Elasticsearch")
            else:
                logger.error("Failed to ping Elasticsearch")
        
        except Exception as e:
            logger.error(f"Error connecting to Elasticsearch: {str(e)}")
            raise
    
    async def search_alerts(
        self,
        index_pattern: str = None,
        query: Dict = None,
        size: int = 100,
        time_range: int = 24
    ) -> List[Dict]:
        """
        Search for alerts in Elasticsearch
        
        Args:
            index_pattern: Index pattern to search (default: soc-alerts-*)
            query: Custom Elasticsearch query
            size: Number of results to return
            time_range: Time range in hours
        
        Returns:
            List of alerts
        """
        try:
            if index_pattern is None:
                index_pattern = f"{settings.ELASTICSEARCH_INDEX_PREFIX}alerts-*"
            
            if query is None:
                # Default query for recent alerts
                query = {
                    "bool": {
                        "must": [
                            {
                                "range": {
                                    "@timestamp": {
                                        "gte": f"now-{time_range}h",
                                        "lte": "now"
                                    }
                                }
                            }
                        ]
                    }
                }
            
            response = self.client.search(
                index=index_pattern,
                query=query,
                size=size,
                sort=[{"@timestamp": {"order": "desc"}}]
            )
            
            alerts = []
            for hit in response["hits"]["hits"]:
                alert = hit["_source"]
                alert["_id"] = hit["_id"]
                alert["_index"] = hit["_index"]
                alerts.append(alert)
            
            logger.info(f"Found {len(alerts)} alerts in Elasticsearch")
            return alerts
        
        except Exception as e:
            logger.error(f"Elasticsearch search error: {str(e)}")
            return []
    
    async def index_alert(self, alert: Dict, index: str = None) -> bool:
        """
        Index an alert in Elasticsearch
        
        Args:
            alert: Alert data to index
            index: Index name (default: soc-alerts-YYYY.MM.DD)
        
        Returns:
            Success status
        """
        try:
            if index is None:
                index = f"{settings.ELASTICSEARCH_INDEX_PREFIX}alerts-{datetime.now().strftime('%Y.%m.%d')}"
            
            alert["@timestamp"] = alert.get("@timestamp", datetime.utcnow().isoformat())
            
            response = self.client.index(
                index=index,
                document=alert
            )
            
            logger.info(f"Indexed alert {response['_id']} in {index}")
            return True
        
        except Exception as e:
            logger.error(f"Error indexing alert: {str(e)}")
            return False
    
    async def aggregate_alerts(
        self,
        field: str,
        time_range: int = 24,
        size: int = 10
    ) -> Dict:
        """
        Aggregate alerts by field
        
        Args:
            field: Field to aggregate on
            time_range: Time range in hours
            size: Number of buckets
        
        Returns:
            Aggregation results
        """
        try:
            query = {
                "bool": {
                    "must": [
                        {
                            "range": {
                                "@timestamp": {
                                    "gte": f"now-{time_range}h",
                                    "lte": "now"
                                }
                            }
                        }
                    ]
                }
            }
            
            aggs = {
                "top_values": {
                    "terms": {
                        "field": f"{field}.keyword",
                        "size": size
                    }
                }
            }
            
            response = self.client.search(
                index=f"{settings.ELASTICSEARCH_INDEX_PREFIX}alerts-*",
                query=query,
                aggs=aggs,
                size=0
            )
            
            return response["aggregations"]["top_values"]["buckets"]
        
        except Exception as e:
            logger.error(f"Elasticsearch aggregation error: {str(e)}")
            return {}
    
    async def get_alert_statistics(self, time_range: int = 24) -> Dict:
        """
        Get alert statistics
        
        Args:
            time_range: Time range in hours
        
        Returns:
            Statistics dictionary
        """
        try:
            query = {
                "bool": {
                    "must": [
                        {
                            "range": {
                                "@timestamp": {
                                    "gte": f"now-{time_range}h",
                                    "lte": "now"
                                }
                            }
                        }
                    ]
                }
            }
            
            aggs = {
                "total_alerts": {
                    "value_count": {
                        "field": "@timestamp"
                    }
                },
                "by_severity": {
                    "terms": {
                        "field": "severity.keyword"
                    }
                },
                "by_source": {
                    "terms": {
                        "field": "source.keyword"
                    }
                },
                "timeline": {
                    "date_histogram": {
                        "field": "@timestamp",
                        "fixed_interval": "1h"
                    }
                }
            }
            
            response = self.client.search(
                index=f"{settings.ELASTICSEARCH_INDEX_PREFIX}alerts-*",
                query=query,
                aggs=aggs,
                size=0
            )
            
            return response["aggregations"]
        
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {}


# Singleton instance
elasticsearch_client = ElasticsearchClient()
