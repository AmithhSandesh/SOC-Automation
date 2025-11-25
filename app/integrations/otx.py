from OTXv2 import OTXv2
from typing import Dict, List
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class AlienVaultOTXClient:
    """AlienVault OTX (Open Threat Exchange) client"""
    
    def __init__(self):
        try:
            self.client = OTXv2(settings.OTX_API_KEY)
            logger.info("Successfully connected to AlienVault OTX")
        except Exception as e:
            logger.error(f"Error connecting to OTX: {str(e)}")
            self.client = None
    
    async def check_ip(self, ip_address: str) -> Dict:
        """
        Check IP address reputation in OTX
        
        Args:
            ip_address: IP address to check
        
        Returns:
            OTX intelligence data
        """
        try:
            if not self.client:
                return {"source": "otx", "error": "Client not initialized"}
            
            result = self.client.get_indicator_details_full(
                indicator_type=OTXv2.IndicatorTypes.IPv4,
                indicator=ip_address
            )
            
            general = result.get("general", {})
            reputation = result.get("reputation", {})
            malware = result.get("malware", {})
            
            enrichment = {
                "source": "otx",
                "type": "ip",
                "value": ip_address,
                "pulse_count": general.get("pulse_info", {}).get("count", 0),
                "reputation_score": reputation.get("reputation", 0),
                "malware_samples": len(malware.get("data", [])),
                "country": general.get("country_name"),
                "city": general.get("city"),
                "asn": general.get("asn"),
                "pulses": []
            }
            
            # Extract pulse information
            pulses = general.get("pulse_info", {}).get("pulses", [])
            for pulse in pulses[:5]:  # Top 5 pulses
                enrichment["pulses"].append({
                    "name": pulse.get("name"),
                    "tags": pulse.get("tags", []),
                    "created": pulse.get("created"),
                    "adversary": pulse.get("adversary")
                })
            
            logger.info(f"OTX IP check for {ip_address}: {enrichment['pulse_count']} pulses")
            return enrichment
        
        except Exception as e:
            logger.error(f"Error checking IP with OTX: {str(e)}")
            return {"source": "otx", "error": str(e)}
    
    async def check_domain(self, domain: str) -> Dict:
        """
        Check domain reputation in OTX
        
        Args:
            domain: Domain to check
        
        Returns:
            OTX intelligence data
        """
        try:
            if not self.client:
                return {"source": "otx", "error": "Client not initialized"}
            
            result = self.client.get_indicator_details_full(
                indicator_type=OTXv2.IndicatorTypes.DOMAIN,
                indicator=domain
            )
            
            general = result.get("general", {})
            malware = result.get("malware", {})
            
            enrichment = {
                "source": "otx",
                "type": "domain",
                "value": domain,
                "pulse_count": general.get("pulse_info", {}).get("count", 0),
                "malware_samples": len(malware.get("data", [])),
                "alexa_rank": general.get("alexa"),
                "pulses": []
            }
            
            # Extract pulse information
            pulses = general.get("pulse_info", {}).get("pulses", [])
            for pulse in pulses[:5]:
                enrichment["pulses"].append({
                    "name": pulse.get("name"),
                    "tags": pulse.get("tags", []),
                    "created": pulse.get("created"),
                    "adversary": pulse.get("adversary")
                })
            
            logger.info(f"OTX domain check for {domain}: {enrichment['pulse_count']} pulses")
            return enrichment
        
        except Exception as e:
            logger.error(f"Error checking domain with OTX: {str(e)}")
            return {"source": "otx", "error": str(e)}
    
    async def check_file_hash(self, file_hash: str) -> Dict:
        """
        Check file hash in OTX
        
        Args:
            file_hash: File hash to check
        
        Returns:
            OTX intelligence data
        """
        try:
            if not self.client:
                return {"source": "otx", "error": "Client not initialized"}
            
            # Determine hash type
            hash_type = OTXv2.IndicatorTypes.FILE_HASH_MD5
            if len(file_hash) == 64:
                hash_type = OTXv2.IndicatorTypes.FILE_HASH_SHA256
            elif len(file_hash) == 40:
                hash_type = OTXv2.IndicatorTypes.FILE_HASH_SHA1
            
            result = self.client.get_indicator_details_full(
                indicator_type=hash_type,
                indicator=file_hash
            )
            
            general = result.get("general", {})
            analysis = result.get("analysis", {})
            
            enrichment = {
                "source": "otx",
                "type": "hash",
                "value": file_hash,
                "pulse_count": general.get("pulse_info", {}).get("count", 0),
                "malware_families": analysis.get("malware", {}).get("families", []),
                "file_class": analysis.get("info", {}).get("file_class"),
                "file_type": analysis.get("info", {}).get("file_type"),
                "pulses": []
            }
            
            # Extract pulse information
            pulses = general.get("pulse_info", {}).get("pulses", [])
            for pulse in pulses[:5]:
                enrichment["pulses"].append({
                    "name": pulse.get("name"),
                    "tags": pulse.get("tags", []),
                    "created": pulse.get("created"),
                    "adversary": pulse.get("adversary")
                })
            
            logger.info(f"OTX hash check for {file_hash}: {enrichment['pulse_count']} pulses")
            return enrichment
        
        except Exception as e:
            logger.error(f"Error checking hash with OTX: {str(e)}")
            return {"source": "otx", "error": str(e)}
    
    async def check_url(self, url: str) -> Dict:
        """
        Check URL in OTX
        
        Args:
            url: URL to check
        
        Returns:
            OTX intelligence data
        """
        try:
            if not self.client:
                return {"source": "otx", "error": "Client not initialized"}
            
            result = self.client.get_indicator_details_full(
                indicator_type=OTXv2.IndicatorTypes.URL,
                indicator=url
            )
            
            general = result.get("general", {})
            
            enrichment = {
                "source": "otx",
                "type": "url",
                "value": url,
                "pulse_count": general.get("pulse_info", {}).get("count", 0),
                "pulses": []
            }
            
            # Extract pulse information
            pulses = general.get("pulse_info", {}).get("pulses", [])
            for pulse in pulses[:5]:
                enrichment["pulses"].append({
                    "name": pulse.get("name"),
                    "tags": pulse.get("tags", []),
                    "created": pulse.get("created"),
                    "adversary": pulse.get("adversary")
                })
            
            logger.info(f"OTX URL check for {url}: {enrichment['pulse_count']} pulses")
            return enrichment
        
        except Exception as e:
            logger.error(f"Error checking URL with OTX: {str(e)}")
            return {"source": "otx", "error": str(e)}


# Singleton instance
otx_client = AlienVaultOTXClient()
