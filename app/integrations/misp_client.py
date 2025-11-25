from pymisp import PyMISP
from typing import List, Dict, Optional
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class MISPClient:
    """MISP Threat Intelligence Platform client"""
    
    def __init__(self):
        try:
            self.client = PyMISP(
                url=settings.MISP_URL,
                key=settings.MISP_API_KEY,
                ssl=settings.MISP_VERIFY_SSL
            )
            logger.info("Successfully connected to MISP")
        except Exception as e:
            logger.error(f"Error connecting to MISP: {str(e)}")
            self.client = None
    
    async def search_ioc(
        self,
        ioc_value: str,
        ioc_type: Optional[str] = None
    ) -> List[Dict]:
        """
        Search for an IOC in MISP
        
        Args:
            ioc_value: IOC value (IP, domain, hash, etc.)
            ioc_type: Type of IOC
        
        Returns:
            List of MISP events containing the IOC
        """
        try:
            if not self.client:
                return []
            
            search_params = {"value": ioc_value}
            if ioc_type:
                search_params["type"] = ioc_type
            
            result = self.client.search(controller="attributes", **search_params)
            
            events = []
            if isinstance(result, dict) and "Attribute" in result:
                for attr in result["Attribute"]:
                    events.append({
                        "event_id": attr.get("event_id"),
                        "category": attr.get("category"),
                        "type": attr.get("type"),
                        "value": attr.get("value"),
                        "comment": attr.get("comment"),
                        "to_ids": attr.get("to_ids"),
                        "timestamp": attr.get("timestamp"),
                        "threat_level": attr.get("Event", {}).get("threat_level_id")
                    })
            
            logger.info(f"Found {len(events)} MISP events for IOC: {ioc_value}")
            return events
        
        except Exception as e:
            logger.error(f"Error searching MISP: {str(e)}")
            return []
    
    async def enrich_ioc(self, ioc_value: str) -> Dict:
        """
        Enrich an IOC with MISP data
        
        Args:
            ioc_value: IOC value
        
        Returns:
            Enrichment data
        """
        try:
            events = await self.search_ioc(ioc_value)
            
            enrichment = {
                "source": "misp",
                "found": len(events) > 0,
                "events_count": len(events),
                "threat_level": "unknown",
                "categories": set(),
                "tags": set(),
                "first_seen": None,
                "last_seen": None
            }
            
            if events:
                # Determine threat level
                threat_levels = [e.get("threat_level") for e in events if e.get("threat_level")]
                if threat_levels:
                    # Lower number = higher threat in MISP
                    enrichment["threat_level"] = min(threat_levels)
                
                # Collect categories and tags
                for event in events:
                    if event.get("category"):
                        enrichment["categories"].add(event["category"])
                
                # Convert sets to lists for JSON serialization
                enrichment["categories"] = list(enrichment["categories"])
                enrichment["tags"] = list(enrichment["tags"])
                
                enrichment["events"] = events[:5]  # Include top 5 events
            
            return enrichment
        
        except Exception as e:
            logger.error(f"Error enriching IOC with MISP: {str(e)}")
            return {"source": "misp", "error": str(e)}
    
    async def add_ioc(
        self,
        event_id: str,
        ioc_value: str,
        ioc_type: str,
        category: str = "Network activity",
        to_ids: bool = True,
        comment: str = ""
    ) -> bool:
        """
        Add an IOC to a MISP event
        
        Args:
            event_id: MISP event ID
            ioc_value: IOC value
            ioc_type: Type of IOC (ip-src, domain, md5, etc.)
            category: MISP category
            to_ids: Mark for IDS
            comment: Optional comment
        
        Returns:
            Success status
        """
        try:
            if not self.client:
                return False
            
            attribute = {
                "type": ioc_type,
                "value": ioc_value,
                "category": category,
                "to_ids": to_ids,
                "comment": comment
            }
            
            result = self.client.add_attribute(event_id, attribute)
            
            if result:
                logger.info(f"Added IOC {ioc_value} to MISP event {event_id}")
                return True
            return False
        
        except Exception as e:
            logger.error(f"Error adding IOC to MISP: {str(e)}")
            return False
    
    async def create_event(
        self,
        info: str,
        threat_level: int = 2,
        analysis: int = 1,
        distribution: int = 0
    ) -> Optional[str]:
        """
        Create a new MISP event
        
        Args:
            info: Event description
            threat_level: 1=High, 2=Medium, 3=Low, 4=Undefined
            analysis: 0=Initial, 1=Ongoing, 2=Complete
            distribution: 0=Org only, 1=Community, 2=Connected, 3=All
        
        Returns:
            Event ID if successful
        """
        try:
            if not self.client:
                return None
            
            event = {
                "info": info,
                "threat_level_id": threat_level,
                "analysis": analysis,
                "distribution": distribution
            }
            
            result = self.client.add_event(event)
            
            if result and "Event" in result:
                event_id = result["Event"]["id"]
                logger.info(f"Created MISP event {event_id}")
                return event_id
            return None
        
        except Exception as e:
            logger.error(f"Error creating MISP event: {str(e)}")
            return None


# Singleton instance
misp_client = MISPClient()
