from thehive4py.api import TheHiveApi
from thehive4py.models import Case, CaseTask, CaseObservable, Alert as TheHiveAlert
from typing import Dict, Optional, List
from datetime import datetime
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class TheHiveClient:
    """TheHive case management integration"""
    
    def __init__(self):
        try:
            self.client = TheHiveApi(
                url=settings.THEHIVE_URL,
                apikey=settings.THEHIVE_API_KEY,
                verify=settings.THEHIVE_VERIFY_SSL
            )
            logger.info("Successfully connected to TheHive")
        except Exception as e:
            logger.error(f"Error connecting to TheHive: {str(e)}")
            self.client = None
    
    async def create_case(
        self,
        title: str,
        description: str,
        severity: int = 2,
        tlp: int = 2,
        tags: List[str] = None,
        **kwargs
    ) -> Optional[str]:
        """
        Create a new case in TheHive
        
        Args:
            title: Case title
            description: Case description
            severity: 1=Low, 2=Medium, 3=High, 4=Critical
            tlp: Traffic Light Protocol (0=White, 1=Green, 2=Amber, 3=Red)
            tags: List of tags
            **kwargs: Additional case fields
        
        Returns:
            Case ID if successful
        """
        try:
            if not self.client:
                return None
            
            if tags is None:
                tags = []
            
            case = Case(
                title=title,
                description=description,
                severity=severity,
                tlp=tlp,
                tags=tags,
                **kwargs
            )
            
            response = self.client.create_case(case)
            
            if response.status_code == 201:
                case_id = response.json()["id"]
                logger.info(f"Created TheHive case {case_id}: {title}")
                return case_id
            else:
                logger.error(f"Failed to create case: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error creating TheHive case: {str(e)}")
            return None
    
    async def create_alert(
        self,
        title: str,
        description: str,
        source: str,
        source_ref: str,
        severity: int = 2,
        tlp: int = 2,
        tags: List[str] = None,
        artifacts: List[Dict] = None
    ) -> Optional[str]:
        """
        Create an alert in TheHive
        
        Args:
            title: Alert title
            description: Alert description
            source: Alert source
            source_ref: Source reference/ID
            severity: 1=Low, 2=Medium, 3=High, 4=Critical
            tlp: Traffic Light Protocol
            tags: List of tags
            artifacts: List of observables/artifacts
        
        Returns:
            Alert ID if successful
        """
        try:
            if not self.client:
                return None
            
            if tags is None:
                tags = []
            if artifacts is None:
                artifacts = []
            
            alert = TheHiveAlert(
                title=title,
                description=description,
                source=source,
                sourceRef=source_ref,
                severity=severity,
                tlp=tlp,
                tags=tags,
                artifacts=artifacts
            )
            
            response = self.client.create_alert(alert)
            
            if response.status_code == 201:
                alert_id = response.json()["id"]
                logger.info(f"Created TheHive alert {alert_id}: {title}")
                return alert_id
            else:
                logger.error(f"Failed to create alert: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error creating TheHive alert: {str(e)}")
            return None
    
    async def add_observable(
        self,
        case_id: str,
        data_type: str,
        data: str,
        message: str = "",
        tags: List[str] = None,
        ioc: bool = False
    ) -> bool:
        """
        Add an observable to a case
        
        Args:
            case_id: TheHive case ID
            data_type: Observable type (ip, domain, hash, etc.)
            data: Observable value
            message: Description
            tags: Tags for the observable
            ioc: Mark as IOC
        
        Returns:
            Success status
        """
        try:
            if not self.client:
                return False
            
            if tags is None:
                tags = []
            
            observable = CaseObservable(
                dataType=data_type,
                data=data,
                message=message,
                tags=tags,
                ioc=ioc
            )
            
            response = self.client.create_case_observable(case_id, observable)
            
            if response.status_code == 201:
                logger.info(f"Added observable {data} to case {case_id}")
                return True
            else:
                logger.error(f"Failed to add observable: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error adding observable: {str(e)}")
            return False
    
    async def add_task(
        self,
        case_id: str,
        title: str,
        description: str = "",
        assignee: Optional[str] = None
    ) -> bool:
        """
        Add a task to a case
        
        Args:
            case_id: TheHive case ID
            title: Task title
            description: Task description
            assignee: User to assign task to
        
        Returns:
            Success status
        """
        try:
            if not self.client:
                return False
            
            task = CaseTask(
                title=title,
                description=description
            )
            
            if assignee:
                task.owner = assignee
            
            response = self.client.create_case_task(case_id, task)
            
            if response.status_code == 201:
                logger.info(f"Added task '{title}' to case {case_id}")
                return True
            else:
                logger.error(f"Failed to add task: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error adding task: {str(e)}")
            return False
    
    async def get_case(self, case_id: str) -> Optional[Dict]:
        """
        Get case details
        
        Args:
            case_id: TheHive case ID
        
        Returns:
            Case data
        """
        try:
            if not self.client:
                return None
            
            response = self.client.get_case(case_id)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get case: {response.status_code}")
                return None
        
        except Exception as e:
            logger.error(f"Error getting case: {str(e)}")
            return None
    
    async def update_case(
        self,
        case_id: str,
        **fields
    ) -> bool:
        """
        Update case fields
        
        Args:
            case_id: TheHive case ID
            **fields: Fields to update
        
        Returns:
            Success status
        """
        try:
            if not self.client:
                return False
            
            response = self.client.update_case(case_id, fields)
            
            if response.status_code == 200:
                logger.info(f"Updated case {case_id}")
                return True
            else:
                logger.error(f"Failed to update case: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error updating case: {str(e)}")
            return False
    
    async def close_case(
        self,
        case_id: str,
        resolution_status: str = "TruePositive",
        summary: str = ""
    ) -> bool:
        """
        Close a case
        
        Args:
            case_id: TheHive case ID
            resolution_status: Resolution status
            summary: Case summary
        
        Returns:
            Success status
        """
        try:
            return await self.update_case(
                case_id,
                status="Resolved",
                resolutionStatus=resolution_status,
                summary=summary
            )
        
        except Exception as e:
            logger.error(f"Error closing case: {str(e)}")
            return False


# Singleton instance
thehive_client = TheHiveClient()
