import yaml
import json
import uuid
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
from app.config import settings
from app.logger import setup_logger
from app.integrations.thehive import thehive_client
from app.services.threat_intel import threat_intel_service

logger = setup_logger(__name__)


class PlaybookEngine:
    """SOAR playbook execution engine"""
    
    def __init__(self):
        self.playbook_path = Path(settings.PLAYBOOK_PATH)
        self.playbook_path.mkdir(exist_ok=True)
        self.actions = self._register_actions()
    
    def _register_actions(self) -> Dict:
        """Register available playbook actions"""
        return {
            "enrich_ioc": self._action_enrich_ioc,
            "create_case": self._action_create_case,
            "add_observable": self._action_add_observable,
            "send_notification": self._action_send_notification,
            "isolate_host": self._action_isolate_host,
            "block_ip": self._action_block_ip,
            "quarantine_file": self._action_quarantine_file,
            "run_script": self._action_run_script,
            "wait": self._action_wait,
            "conditional": self._action_conditional
        }
    
    async def execute_playbook(
        self,
        playbook_name: str,
        context: Dict
    ) -> Dict:
        """
        Execute a playbook
        
        Args:
            playbook_name: Name of the playbook to execute
            context: Execution context (alert data, etc.)
        
        Returns:
            Execution results
        """
        execution_id = str(uuid.uuid4())
        logger.info(f"Starting playbook execution {execution_id}: {playbook_name}")
        
        try:
            # Load playbook
            playbook = self._load_playbook(playbook_name)
            if not playbook:
                return {
                    "execution_id": execution_id,
                    "status": "failed",
                    "error": f"Playbook {playbook_name} not found"
                }
            
            # Initialize execution state
            execution_state = {
                "execution_id": execution_id,
                "playbook_name": playbook_name,
                "status": "running",
                "started_at": datetime.utcnow().isoformat(),
                "context": context,
                "steps": [],
                "results": {}
            }
            
            # Execute steps
            for step in playbook.get("steps", []):
                step_result = await self._execute_step(step, execution_state)
                execution_state["steps"].append(step_result)
                
                # Stop on failure if configured
                if step_result["status"] == "failed" and not step.get("continue_on_error", False):
                    execution_state["status"] = "failed"
                    break
            
            # Mark as completed if all steps succeeded
            if execution_state["status"] == "running":
                execution_state["status"] = "completed"
            
            execution_state["completed_at"] = datetime.utcnow().isoformat()
            
            logger.info(f"Playbook execution {execution_id} {execution_state['status']}")
            return execution_state
        
        except Exception as e:
            logger.error(f"Playbook execution error: {str(e)}")
            return {
                "execution_id": execution_id,
                "status": "failed",
                "error": str(e)
            }
    
    def _load_playbook(self, playbook_name: str) -> Optional[Dict]:
        """Load playbook from file"""
        try:
            playbook_file = self.playbook_path / f"{playbook_name}.yaml"
            if not playbook_file.exists():
                playbook_file = self.playbook_path / f"{playbook_name}.yml"
            
            if playbook_file.exists():
                with open(playbook_file, 'r') as f:
                    return yaml.safe_load(f)
            
            logger.error(f"Playbook file not found: {playbook_name}")
            return None
        
        except Exception as e:
            logger.error(f"Error loading playbook: {str(e)}")
            return None
    
    async def _execute_step(self, step: Dict, execution_state: Dict) -> Dict:
        """Execute a single playbook step"""
        step_name = step.get("name", "Unnamed Step")
        action = step.get("action")
        
        logger.info(f"Executing step: {step_name} ({action})")
        
        step_result = {
            "name": step_name,
            "action": action,
            "status": "success",
            "started_at": datetime.utcnow().isoformat()
        }
        
        try:
            # Get action handler
            action_handler = self.actions.get(action)
            if not action_handler:
                step_result["status"] = "failed"
                step_result["error"] = f"Unknown action: {action}"
                return step_result
            
            # Execute action
            parameters = step.get("parameters", {})
            # Resolve parameters from context
            resolved_params = self._resolve_parameters(parameters, execution_state)
            
            result = await action_handler(resolved_params, execution_state)
            step_result["result"] = result
            
            # Store result in execution state if output_var is specified
            if step.get("output_var"):
                execution_state["results"][step["output_var"]] = result
        
        except Exception as e:
            logger.error(f"Step execution error: {str(e)}")
            step_result["status"] = "failed"
            step_result["error"] = str(e)
        
        finally:
            step_result["completed_at"] = datetime.utcnow().isoformat()
        
        return step_result
    
    def _resolve_parameters(self, parameters: Dict, execution_state: Dict) -> Dict:
        """Resolve parameter values from context"""
        resolved = {}
        
        for key, value in parameters.items():
            if isinstance(value, str) and value.startswith("$"):
                # Variable reference
                var_path = value[1:].split(".")
                resolved_value = execution_state
                
                for part in var_path:
                    if isinstance(resolved_value, dict):
                        resolved_value = resolved_value.get(part)
                    else:
                        resolved_value = None
                        break
                
                resolved[key] = resolved_value
            else:
                resolved[key] = value
        
        return resolved
    
    # Action implementations
    
    async def _action_enrich_ioc(self, params: Dict, state: Dict) -> Dict:
        """Enrich IOC with threat intelligence"""
        ioc_value = params.get("ioc_value")
        ioc_type = params.get("ioc_type", "ip")
        
        enrichment = await threat_intel_service.enrich_ioc(ioc_value, ioc_type)
        return enrichment
    
    async def _action_create_case(self, params: Dict, state: Dict) -> Dict:
        """Create a case in TheHive"""
        case_id = await thehive_client.create_case(
            title=params.get("title"),
            description=params.get("description"),
            severity=params.get("severity", 2),
            tlp=params.get("tlp", 2),
            tags=params.get("tags", [])
        )
        
        return {"case_id": case_id, "success": case_id is not None}
    
    async def _action_add_observable(self, params: Dict, state: Dict) -> Dict:
        """Add observable to a case"""
        success = await thehive_client.add_observable(
            case_id=params.get("case_id"),
            data_type=params.get("data_type"),
            data=params.get("data"),
            message=params.get("message", ""),
            tags=params.get("tags", []),
            ioc=params.get("ioc", False)
        )
        
        return {"success": success}
    
    async def _action_send_notification(self, params: Dict, state: Dict) -> Dict:
        """Send notification (email, Slack, etc.)"""
        # Placeholder for notification logic
        logger.info(f"Notification: {params.get('message')}")
        return {"sent": True, "message": params.get("message")}
    
    async def _action_isolate_host(self, params: Dict, state: Dict) -> Dict:
        """Isolate a host from the network"""
        host = params.get("host")
        logger.info(f"Isolating host: {host}")
        # Placeholder for EDR integration
        return {"isolated": True, "host": host}
    
    async def _action_block_ip(self, params: Dict, state: Dict) -> Dict:
        """Block an IP address"""
        ip_address = params.get("ip_address")
        logger.info(f"Blocking IP: {ip_address}")
        # Placeholder for firewall integration
        return {"blocked": True, "ip": ip_address}
    
    async def _action_quarantine_file(self, params: Dict, state: Dict) -> Dict:
        """Quarantine a file"""
        file_path = params.get("file_path")
        file_hash = params.get("file_hash")
        logger.info(f"Quarantining file: {file_path or file_hash}")
        # Placeholder for EDR integration
        return {"quarantined": True}
    
    async def _action_run_script(self, params: Dict, state: Dict) -> Dict:
        """Run a remediation script"""
        script = params.get("script")
        logger.info(f"Running script: {script}")
        # Placeholder for script execution
        return {"executed": True, "script": script}
    
    async def _action_wait(self, params: Dict, state: Dict) -> Dict:
        """Wait for specified duration"""
        import asyncio
        duration = params.get("duration", 1)
        await asyncio.sleep(duration)
        return {"waited": duration}
    
    async def _action_conditional(self, params: Dict, state: Dict) -> Dict:
        """Conditional execution"""
        condition = params.get("condition")
        # Simple condition evaluation
        # In production, use a safer evaluation method
        return {"condition_met": bool(condition)}
    
    def create_playbook_template(self, name: str, description: str) -> str:
        """
        Create a playbook template
        
        Args:
            name: Playbook name
            description: Playbook description
        
        Returns:
            Path to created playbook file
        """
        template = {
            "name": name,
            "description": description,
            "version": "1.0",
            "enabled": True,
            "triggers": [
                {
                    "type": "alert",
                    "conditions": {
                        "severity": ["high", "critical"]
                    }
                }
            ],
            "steps": [
                {
                    "name": "Enrich IOCs",
                    "action": "enrich_ioc",
                    "parameters": {
                        "ioc_value": "$context.alert.source_ip",
                        "ioc_type": "ip"
                    },
                    "output_var": "enrichment"
                },
                {
                    "name": "Create TheHive Case",
                    "action": "create_case",
                    "parameters": {
                        "title": "$context.alert.title",
                        "description": "$context.alert.description",
                        "severity": 3,
                        "tags": ["automated", "soc-automation"]
                    },
                    "output_var": "case"
                }
            ]
        }
        
        playbook_file = self.playbook_path / f"{name}.yaml"
        with open(playbook_file, 'w') as f:
            yaml.dump(template, f, default_flow_style=False)
        
        logger.info(f"Created playbook template: {playbook_file}")
        return str(playbook_file)


# Singleton instance
playbook_engine = PlaybookEngine()
