from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import asyncio
from app.config import settings
from app.logger import setup_logger
from app.database import SessionLocal
from app.models import Alert, CorrelationRule

logger = setup_logger(__name__)


class CorrelationEngine:
    """Real-time event correlation engine"""
    
    def __init__(self):
        self.event_buffer = defaultdict(list)
        self.correlation_rules = []
        self.window_seconds = settings.CORRELATION_WINDOW_SECONDS
        self.threshold = settings.CORRELATION_THRESHOLD
        self._load_rules()
    
    def _load_rules(self):
        """Load correlation rules from database"""
        try:
            db = SessionLocal()
            rules = db.query(CorrelationRule).filter(
                CorrelationRule.is_active == True
            ).all()
            
            self.correlation_rules = [
                {
                    "rule_id": rule.rule_id,
                    "name": rule.name,
                    "conditions": rule.conditions,
                    "time_window": rule.time_window or self.window_seconds,
                    "threshold": rule.threshold or self.threshold,
                    "severity": rule.severity
                }
                for rule in rules
            ]
            
            logger.info(f"Loaded {len(self.correlation_rules)} correlation rules")
            db.close()
        
        except Exception as e:
            logger.error(f"Error loading correlation rules: {str(e)}")
    
    async def correlate_events(
        self,
        event: Dict,
        correlation_key: Optional[str] = None
    ) -> List[Dict]:
        """
        Correlate a new event with existing events
        
        Args:
            event: Event data
            correlation_key: Key to correlate on (e.g., source_ip, user)
        
        Returns:
            List of correlated incidents
        """
        try:
            if correlation_key is None:
                correlation_key = event.get("source_ip") or event.get("user") or "default"
            
            # Add event to buffer
            event["timestamp"] = event.get("timestamp", datetime.utcnow())
            self.event_buffer[correlation_key].append(event)
            
            # Clean old events from buffer
            self._clean_buffer(correlation_key)
            
            # Check for correlations
            correlated_incidents = []
            
            for rule in self.correlation_rules:
                incident = self._check_rule(correlation_key, rule)
                if incident:
                    correlated_incidents.append(incident)
            
            return correlated_incidents
        
        except Exception as e:
            logger.error(f"Error correlating events: {str(e)}")
            return []
    
    def _clean_buffer(self, correlation_key: str):
        """Remove old events from buffer"""
        cutoff_time = datetime.utcnow() - timedelta(seconds=self.window_seconds)
        
        self.event_buffer[correlation_key] = [
            event for event in self.event_buffer[correlation_key]
            if event["timestamp"] > cutoff_time
        ]
    
    def _check_rule(self, correlation_key: str, rule: Dict) -> Optional[Dict]:
        """Check if a correlation rule matches"""
        try:
            events = self.event_buffer[correlation_key]
            time_window = rule["time_window"]
            threshold = rule["threshold"]
            conditions = rule["conditions"]
            
            # Filter events by time window
            cutoff_time = datetime.utcnow() - timedelta(seconds=time_window)
            recent_events = [e for e in events if e["timestamp"] > cutoff_time]
            
            # Match events against conditions
            matched_events = []
            
            for event in recent_events:
                if self._matches_conditions(event, conditions):
                    matched_events.append(event)
            
            # Check if threshold is met
            if len(matched_events) >= threshold:
                incident = {
                    "rule_id": rule["rule_id"],
                    "rule_name": rule["name"],
                    "correlation_key": correlation_key,
                    "event_count": len(matched_events),
                    "severity": rule["severity"],
                    "events": matched_events,
                    "detected_at": datetime.utcnow().isoformat()
                }
                
                logger.warning(
                    f"Correlation detected: {rule['name']} - "
                    f"{len(matched_events)} events for {correlation_key}"
                )
                
                return incident
            
            return None
        
        except Exception as e:
            logger.error(f"Error checking correlation rule: {str(e)}")
            return None
    
    def _matches_conditions(self, event: Dict, conditions: Dict) -> bool:
        """Check if event matches rule conditions"""
        try:
            for key, value in conditions.items():
                event_value = event.get(key)
                
                # Handle different condition types
                if isinstance(value, list):
                    # Check if event value is in list
                    if event_value not in value:
                        return False
                elif isinstance(value, dict):
                    # Handle operators (gt, lt, eq, contains, etc.)
                    if not self._evaluate_condition(event_value, value):
                        return False
                else:
                    # Direct equality
                    if event_value != value:
                        return False
            
            return True
        
        except Exception as e:
            logger.error(f"Error matching conditions: {str(e)}")
            return False
    
    def _evaluate_condition(self, value, condition: Dict) -> bool:
        """Evaluate a condition with operators"""
        operator = condition.get("op", "eq")
        target = condition.get("value")
        
        if operator == "eq":
            return value == target
        elif operator == "ne":
            return value != target
        elif operator == "gt":
            return value > target
        elif operator == "lt":
            return value < target
        elif operator == "gte":
            return value >= target
        elif operator == "lte":
            return value <= target
        elif operator == "contains":
            return target in str(value)
        elif operator == "regex":
            import re
            return bool(re.search(target, str(value)))
        
        return False
    
    async def add_rule(
        self,
        name: str,
        description: str,
        conditions: Dict,
        time_window: int,
        threshold: int,
        severity: str
    ) -> bool:
        """
        Add a new correlation rule
        
        Args:
            name: Rule name
            description: Rule description
            conditions: Matching conditions
            time_window: Time window in seconds
            threshold: Number of events to trigger
            severity: Incident severity
        
        Returns:
            Success status
        """
        try:
            db = SessionLocal()
            
            rule = CorrelationRule(
                rule_id=f"rule_{len(self.correlation_rules) + 1}",
                name=name,
                description=description,
                conditions=conditions,
                time_window=time_window,
                threshold=threshold,
                severity=severity,
                is_active=True
            )
            
            db.add(rule)
            db.commit()
            
            # Reload rules
            self._load_rules()
            
            logger.info(f"Added correlation rule: {name}")
            db.close()
            return True
        
        except Exception as e:
            logger.error(f"Error adding correlation rule: {str(e)}")
            return False
    
    def get_correlation_statistics(self) -> Dict:
        """Get correlation engine statistics"""
        total_events = sum(len(events) for events in self.event_buffer.values())
        
        return {
            "total_correlation_keys": len(self.event_buffer),
            "total_buffered_events": total_events,
            "active_rules": len(self.correlation_rules),
            "window_seconds": self.window_seconds,
            "threshold": self.threshold
        }


# Singleton instance
correlation_engine = CorrelationEngine()
