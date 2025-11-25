from typing import Dict, List
import asyncio
from app.integrations.misp_client import misp_client
from app.integrations.virustotal import virustotal_client
from app.integrations.otx import otx_client
from app.logger import setup_logger

logger = setup_logger(__name__)


class ThreatIntelligenceService:
    """Unified threat intelligence enrichment service"""
    
    async def enrich_ioc(
        self,
        ioc_value: str,
        ioc_type: str,
        sources: List[str] = None
    ) -> Dict:
        """
        Enrich an IOC using multiple threat intelligence sources
        
        Args:
            ioc_value: IOC value (IP, domain, hash, URL)
            ioc_type: Type of IOC
            sources: List of sources to use (default: all)
        
        Returns:
            Combined enrichment data
        """
        if sources is None:
            sources = ["misp", "virustotal", "otx"]
        
        enrichment_data = {
            "ioc_value": ioc_value,
            "ioc_type": ioc_type,
            "sources": {},
            "verdict": "unknown",
            "confidence": 0,
            "threat_score": 0
        }
        
        # Run enrichment tasks in parallel
        tasks = []
        
        if "misp" in sources:
            tasks.append(self._enrich_with_misp(ioc_value))
        if "virustotal" in sources:
            tasks.append(self._enrich_with_virustotal(ioc_value, ioc_type))
        if "otx" in sources:
            tasks.append(self._enrich_with_otx(ioc_value, ioc_type))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine results
        for result in results:
            if isinstance(result, dict) and "source" in result:
                source = result.get("source")
                enrichment_data["sources"][source] = result
        
        # Calculate verdict and confidence
        enrichment_data = self._calculate_verdict(enrichment_data)
        
        logger.info(f"IOC enrichment completed for {ioc_value}: {enrichment_data['verdict']}")
        return enrichment_data
    
    async def _enrich_with_misp(self, ioc_value: str) -> Dict:
        """Enrich with MISP"""
        return await misp_client.enrich_ioc(ioc_value)
    
    async def _enrich_with_virustotal(self, ioc_value: str, ioc_type: str) -> Dict:
        """Enrich with VirusTotal"""
        if ioc_type == "ip":
            return await virustotal_client.check_ip(ioc_value)
        elif ioc_type == "domain":
            return await virustotal_client.check_domain(ioc_value)
        elif ioc_type == "hash":
            return await virustotal_client.check_file_hash(ioc_value)
        elif ioc_type == "url":
            return await virustotal_client.check_url(ioc_value)
        return {"source": "virustotal", "error": "Unsupported IOC type"}
    
    async def _enrich_with_otx(self, ioc_value: str, ioc_type: str) -> Dict:
        """Enrich with AlienVault OTX"""
        if ioc_type == "ip":
            return await otx_client.check_ip(ioc_value)
        elif ioc_type == "domain":
            return await otx_client.check_domain(ioc_value)
        elif ioc_type == "hash":
            return await otx_client.check_file_hash(ioc_value)
        elif ioc_type == "url":
            return await otx_client.check_url(ioc_value)
        return {"source": "otx", "error": "Unsupported IOC type"}
    
    def _calculate_verdict(self, enrichment_data: Dict) -> Dict:
        """
        Calculate overall verdict based on all sources
        
        Args:
            enrichment_data: Enrichment data with all sources
        
        Returns:
            Updated enrichment data with verdict
        """
        scores = []
        malicious_count = 0
        suspicious_count = 0
        
        # VirusTotal scoring
        vt_data = enrichment_data["sources"].get("virustotal", {})
        if not vt_data.get("error"):
            vt_malicious = vt_data.get("malicious", 0)
            vt_suspicious = vt_data.get("suspicious", 0)
            
            if vt_malicious > 0:
                malicious_count += 1
                scores.append(min(vt_malicious / 10, 1.0) * 100)  # Normalize to 0-100
            elif vt_suspicious > 0:
                suspicious_count += 1
                scores.append(min(vt_suspicious / 10, 0.7) * 100)
        
        # MISP scoring
        misp_data = enrichment_data["sources"].get("misp", {})
        if misp_data.get("found"):
            threat_level = misp_data.get("threat_level", 4)
            if threat_level <= 2:  # High or Medium threat
                malicious_count += 1
                scores.append((5 - threat_level) / 4 * 100)
        
        # OTX scoring
        otx_data = enrichment_data["sources"].get("otx", {})
        if not otx_data.get("error"):
            pulse_count = otx_data.get("pulse_count", 0)
            if pulse_count > 0:
                suspicious_count += 1
                scores.append(min(pulse_count / 5, 0.8) * 100)
        
        # Calculate final verdict
        if malicious_count >= 2:
            enrichment_data["verdict"] = "malicious"
            enrichment_data["confidence"] = 90
        elif malicious_count >= 1:
            enrichment_data["verdict"] = "suspicious"
            enrichment_data["confidence"] = 70
        elif suspicious_count >= 2:
            enrichment_data["verdict"] = "suspicious"
            enrichment_data["confidence"] = 60
        elif suspicious_count >= 1:
            enrichment_data["verdict"] = "low_risk"
            enrichment_data["confidence"] = 40
        else:
            enrichment_data["verdict"] = "clean"
            enrichment_data["confidence"] = 30
        
        # Calculate average threat score
        if scores:
            enrichment_data["threat_score"] = sum(scores) / len(scores)
        
        return enrichment_data
    
    async def enrich_alert(self, alert_data: Dict) -> Dict:
        """
        Enrich an alert with threat intelligence
        
        Args:
            alert_data: Alert data containing IOCs
        
        Returns:
            Enriched alert data
        """
        enriched = alert_data.copy()
        enriched["enrichments"] = []
        
        # Extract IOCs from alert
        iocs = self._extract_iocs(alert_data)
        
        # Enrich each IOC
        for ioc in iocs:
            enrichment = await self.enrich_ioc(
                ioc["value"],
                ioc["type"]
            )
            enriched["enrichments"].append(enrichment)
        
        # Update alert severity based on enrichments
        if any(e["verdict"] == "malicious" for e in enriched["enrichments"]):
            enriched["enriched_severity"] = "critical"
        elif any(e["verdict"] == "suspicious" for e in enriched["enrichments"]):
            enriched["enriched_severity"] = "high"
        else:
            enriched["enriched_severity"] = alert_data.get("severity", "medium")
        
        return enriched
    
    def _extract_iocs(self, alert_data: Dict) -> List[Dict]:
        """
        Extract IOCs from alert data
        
        Args:
            alert_data: Alert data
        
        Returns:
            List of IOCs
        """
        import re
        
        iocs = []
        text = str(alert_data)
        
        # IP addresses
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        ips = re.findall(ip_pattern, text)
        for ip in set(ips):
            if not ip.startswith(('10.', '172.', '192.168.', '127.')):
                iocs.append({"type": "ip", "value": ip})
        
        # Domain names
        domain_pattern = r'\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}\b'
        domains = re.findall(domain_pattern, text.lower())
        for domain in set(domains):
            iocs.append({"type": "domain", "value": domain})
        
        # MD5 hashes
        md5_pattern = r'\b[a-f0-9]{32}\b'
        md5s = re.findall(md5_pattern, text.lower())
        for md5 in set(md5s):
            iocs.append({"type": "hash", "value": md5})
        
        # SHA256 hashes
        sha256_pattern = r'\b[a-f0-9]{64}\b'
        sha256s = re.findall(sha256_pattern, text.lower())
        for sha256 in set(sha256s):
            iocs.append({"type": "hash", "value": sha256})
        
        return iocs


# Singleton instance
threat_intel_service = ThreatIntelligenceService()
