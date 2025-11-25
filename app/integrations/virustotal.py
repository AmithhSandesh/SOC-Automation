import requests
from typing import Dict, Optional
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class VirusTotalClient:
    """VirusTotal API client for threat intelligence"""
    
    def __init__(self):
        self.api_key = settings.VIRUSTOTAL_API_KEY
        self.base_url = "https://www.virustotal.com/api/v3"
        self.headers = {
            "x-apikey": self.api_key,
            "Accept": "application/json"
        }
    
    async def check_ip(self, ip_address: str) -> Dict:
        """
        Check IP address reputation
        
        Args:
            ip_address: IP address to check
        
        Returns:
            VirusTotal analysis data
        """
        try:
            url = f"{self.base_url}/ip_addresses/{ip_address}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()["data"]
                attributes = data.get("attributes", {})
                
                result = {
                    "source": "virustotal",
                    "type": "ip",
                    "value": ip_address,
                    "reputation": attributes.get("reputation", 0),
                    "malicious": attributes.get("last_analysis_stats", {}).get("malicious", 0),
                    "suspicious": attributes.get("last_analysis_stats", {}).get("suspicious", 0),
                    "harmless": attributes.get("last_analysis_stats", {}).get("harmless", 0),
                    "country": attributes.get("country"),
                    "asn": attributes.get("asn"),
                    "network": attributes.get("network")
                }
                
                logger.info(f"VirusTotal IP check for {ip_address}: {result['malicious']} malicious")
                return result
            else:
                logger.error(f"VirusTotal IP check failed: {response.status_code}")
                return {"source": "virustotal", "error": f"Status {response.status_code}"}
        
        except Exception as e:
            logger.error(f"Error checking IP with VirusTotal: {str(e)}")
            return {"source": "virustotal", "error": str(e)}
    
    async def check_domain(self, domain: str) -> Dict:
        """
        Check domain reputation
        
        Args:
            domain: Domain to check
        
        Returns:
            VirusTotal analysis data
        """
        try:
            url = f"{self.base_url}/domains/{domain}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()["data"]
                attributes = data.get("attributes", {})
                
                result = {
                    "source": "virustotal",
                    "type": "domain",
                    "value": domain,
                    "reputation": attributes.get("reputation", 0),
                    "malicious": attributes.get("last_analysis_stats", {}).get("malicious", 0),
                    "suspicious": attributes.get("last_analysis_stats", {}).get("suspicious", 0),
                    "harmless": attributes.get("last_analysis_stats", {}).get("harmless", 0),
                    "categories": attributes.get("categories", {}),
                    "creation_date": attributes.get("creation_date"),
                    "last_update_date": attributes.get("last_update_date")
                }
                
                logger.info(f"VirusTotal domain check for {domain}: {result['malicious']} malicious")
                return result
            else:
                logger.error(f"VirusTotal domain check failed: {response.status_code}")
                return {"source": "virustotal", "error": f"Status {response.status_code}"}
        
        except Exception as e:
            logger.error(f"Error checking domain with VirusTotal: {str(e)}")
            return {"source": "virustotal", "error": str(e)}
    
    async def check_file_hash(self, file_hash: str) -> Dict:
        """
        Check file hash reputation
        
        Args:
            file_hash: File hash (MD5, SHA1, or SHA256)
        
        Returns:
            VirusTotal analysis data
        """
        try:
            url = f"{self.base_url}/files/{file_hash}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()["data"]
                attributes = data.get("attributes", {})
                
                result = {
                    "source": "virustotal",
                    "type": "hash",
                    "value": file_hash,
                    "malicious": attributes.get("last_analysis_stats", {}).get("malicious", 0),
                    "suspicious": attributes.get("last_analysis_stats", {}).get("suspicious", 0),
                    "harmless": attributes.get("last_analysis_stats", {}).get("harmless", 0),
                    "undetected": attributes.get("last_analysis_stats", {}).get("undetected", 0),
                    "meaningful_name": attributes.get("meaningful_name"),
                    "file_type": attributes.get("type_description"),
                    "size": attributes.get("size"),
                    "tags": attributes.get("tags", [])
                }
                
                logger.info(f"VirusTotal hash check for {file_hash}: {result['malicious']} malicious")
                return result
            else:
                logger.error(f"VirusTotal hash check failed: {response.status_code}")
                return {"source": "virustotal", "error": f"Status {response.status_code}"}
        
        except Exception as e:
            logger.error(f"Error checking hash with VirusTotal: {str(e)}")
            return {"source": "virustotal", "error": str(e)}
    
    async def check_url(self, url: str) -> Dict:
        """
        Check URL reputation
        
        Args:
            url: URL to check
        
        Returns:
            VirusTotal analysis data
        """
        try:
            import base64
            # URL needs to be base64 encoded without padding
            url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
            
            api_url = f"{self.base_url}/urls/{url_id}"
            response = requests.get(api_url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()["data"]
                attributes = data.get("attributes", {})
                
                result = {
                    "source": "virustotal",
                    "type": "url",
                    "value": url,
                    "malicious": attributes.get("last_analysis_stats", {}).get("malicious", 0),
                    "suspicious": attributes.get("last_analysis_stats", {}).get("suspicious", 0),
                    "harmless": attributes.get("last_analysis_stats", {}).get("harmless", 0),
                    "categories": attributes.get("categories", {}),
                    "last_analysis_date": attributes.get("last_analysis_date")
                }
                
                logger.info(f"VirusTotal URL check for {url}: {result['malicious']} malicious")
                return result
            else:
                logger.error(f"VirusTotal URL check failed: {response.status_code}")
                return {"source": "virustotal", "error": f"Status {response.status_code}"}
        
        except Exception as e:
            logger.error(f"Error checking URL with VirusTotal: {str(e)}")
            return {"source": "virustotal", "error": str(e)}


# Singleton instance
virustotal_client = VirusTotalClient()
