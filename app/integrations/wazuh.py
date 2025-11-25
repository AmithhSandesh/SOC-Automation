import requests
import urllib3
from typing import List, Dict, Optional
from datetime import datetime
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)

# Disable SSL warnings if needed
if not settings.WAZUH_VERIFY_SSL:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class WazuhClient:
    """Wazuh API client for security event management"""
    
    def __init__(self):
        self.api_url = settings.WAZUH_API_URL
        self.username = settings.WAZUH_API_USERNAME
        self.password = settings.WAZUH_API_PASSWORD
        self.verify_ssl = settings.WAZUH_VERIFY_SSL
        self.token = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Wazuh API"""
        try:
            auth_url = f"{self.api_url}/security/user/authenticate"
            response = requests.post(
                auth_url,
                auth=(self.username, self.password),
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                self.token = response.json()["data"]["token"]
                logger.info("Successfully authenticated with Wazuh API")
            else:
                logger.error(f"Wazuh authentication failed: {response.status_code}")
        
        except Exception as e:
            logger.error(f"Error authenticating with Wazuh: {str(e)}")
    
    def _get_headers(self) -> Dict:
        """Get request headers with authentication token"""
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    async def get_alerts(
        self,
        agent_id: Optional[str] = None,
        rule_id: Optional[str] = None,
        level: Optional[int] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Fetch alerts from Wazuh
        
        Args:
            agent_id: Filter by agent ID
            rule_id: Filter by rule ID
            level: Minimum alert level
            limit: Maximum number of alerts
        
        Returns:
            List of alerts
        """
        try:
            url = f"{self.api_url}/security/alerts"
            params = {"limit": limit, "sort": "-timestamp"}
            
            if agent_id:
                params["agent.id"] = agent_id
            if rule_id:
                params["rule.id"] = rule_id
            if level:
                params["rule.level"] = f">={level}"
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                alerts = response.json()["data"]["affected_items"]
                logger.info(f"Retrieved {len(alerts)} alerts from Wazuh")
                return alerts
            else:
                logger.error(f"Failed to fetch Wazuh alerts: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error fetching Wazuh alerts: {str(e)}")
            return []
    
    async def get_agents(self, status: Optional[str] = None) -> List[Dict]:
        """
        Get Wazuh agents
        
        Args:
            status: Filter by agent status (active, disconnected, etc.)
        
        Returns:
            List of agents
        """
        try:
            url = f"{self.api_url}/agents"
            params = {}
            
            if status:
                params["status"] = status
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                agents = response.json()["data"]["affected_items"]
                logger.info(f"Retrieved {len(agents)} agents from Wazuh")
                return agents
            else:
                logger.error(f"Failed to fetch Wazuh agents: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error fetching Wazuh agents: {str(e)}")
            return []
    
    async def get_agent_details(self, agent_id: str) -> Optional[Dict]:
        """
        Get detailed information about an agent
        
        Args:
            agent_id: Agent ID
        
        Returns:
            Agent details
        """
        try:
            url = f"{self.api_url}/agents/{agent_id}"
            response = requests.get(
                url,
                headers=self._get_headers(),
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                return response.json()["data"]["affected_items"][0]
            else:
                logger.error(f"Failed to fetch agent details: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error fetching agent details: {str(e)}")
            return None
    
    async def get_rules(self, rule_id: Optional[str] = None) -> List[Dict]:
        """
        Get Wazuh rules
        
        Args:
            rule_id: Specific rule ID to fetch
        
        Returns:
            List of rules
        """
        try:
            url = f"{self.api_url}/rules"
            params = {}
            
            if rule_id:
                params["rule_ids"] = rule_id
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                rules = response.json()["data"]["affected_items"]
                logger.info(f"Retrieved {len(rules)} rules from Wazuh")
                return rules
            else:
                logger.error(f"Failed to fetch Wazuh rules: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error fetching Wazuh rules: {str(e)}")
            return []
    
    async def get_security_events(
        self,
        agent_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get security events from Wazuh
        
        Args:
            agent_id: Filter by agent ID
            limit: Maximum number of events
        
        Returns:
            List of security events
        """
        try:
            url = f"{self.api_url}/security/events"
            params = {"limit": limit, "sort": "-timestamp"}
            
            if agent_id:
                params["agent_id"] = agent_id
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                events = response.json()["data"]["affected_items"]
                logger.info(f"Retrieved {len(events)} security events from Wazuh")
                return events
            else:
                logger.error(f"Failed to fetch security events: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error fetching security events: {str(e)}")
            return []
    
    async def restart_agent(self, agent_id: str) -> bool:
        """
        Restart a Wazuh agent
        
        Args:
            agent_id: Agent ID
        
        Returns:
            Success status
        """
        try:
            url = f"{self.api_url}/agents/{agent_id}/restart"
            response = requests.put(
                url,
                headers=self._get_headers(),
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully restarted agent {agent_id}")
                return True
            else:
                logger.error(f"Failed to restart agent: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error restarting agent: {str(e)}")
            return False


# Singleton instance
wazuh_client = WazuhClient()
