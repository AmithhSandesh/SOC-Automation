# API Documentation

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints (except `/auth/register` and `/auth/login`) require JWT authentication.

### Obtaining a Token

**Endpoint:** `POST /auth/login`

**Request:**

```json
{
  "username": "analyst",
  "password": "SecurePassword123!"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "analyst",
    "email": "analyst@example.com",
    "is_admin": false
  }
}
```

### Using the Token

Include the token in the Authorization header:

```
Authorization: Bearer <your-token>
```

## Endpoints

### Authentication

#### Register User

```http
POST /auth/register
Content-Type: application/json

{
  "username": "analyst",
  "email": "analyst@example.com",
  "password": "SecurePassword123!"
}
```

Response: `201 Created`

```json
{
  "message": "User created successfully",
  "user_id": 1
}
```

#### Login

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=analyst&password=SecurePassword123!
```

Response: `200 OK` (see Authentication section)

---

### SIEM Integration

#### Get Elasticsearch Alerts

```http
GET /siem/alerts?time_range=24&size=100
Authorization: Bearer <token>
```

**Query Parameters:**

- `time_range` (int): Time range in hours (default: 24)
- `size` (int): Number of results (default: 100)

Response:

```json
{
  "alerts": [
    {
      "_id": "alert-12345",
      "_index": "soc-alerts-2025.11.25",
      "@timestamp": "2025-11-25T10:30:00Z",
      "severity": "high",
      "title": "Suspicious Network Activity"
    }
  ],
  "count": 1
}
```

#### Get SIEM Statistics

```http
GET /siem/statistics?time_range=24
Authorization: Bearer <token>
```

Response:

```json
{
  "total_alerts": 150,
  "by_severity": [
    {"key": "critical", "doc_count": 10},
    {"key": "high", "doc_count": 40},
    {"key": "medium", "doc_count": 70},
    {"key": "low", "doc_count": 30}
  ],
  "timeline": [...]
}
```

#### Get Wazuh Alerts

```http
GET /wazuh/alerts?level=10&limit=100
Authorization: Bearer <token>
```

**Query Parameters:**

- `level` (int): Minimum alert level
- `limit` (int): Maximum results

#### Get Wazuh Agents

```http
GET /wazuh/agents?status=active
Authorization: Bearer <token>
```

**Query Parameters:**

- `status` (string): Filter by status (active, disconnected)

---

### Threat Intelligence

#### Enrich IOC

```http
POST /threat-intel/enrich
Authorization: Bearer <token>
Content-Type: application/json

{
  "ioc_value": "192.168.1.100",
  "ioc_type": "ip",
  "sources": ["misp", "virustotal", "otx"]
}
```

Response:

```json
{
  "ioc_value": "192.168.1.100",
  "ioc_type": "ip",
  "verdict": "malicious",
  "confidence": 90,
  "threat_score": 85.5,
  "sources": {
    "virustotal": {
      "malicious": 5,
      "suspicious": 2,
      "reputation": -50
    },
    "misp": {
      "found": true,
      "events_count": 3
    },
    "otx": {
      "pulse_count": 7
    }
  }
}
```

#### Enrich Alert

```http
POST /threat-intel/enrich-alert
Authorization: Bearer <token>
Content-Type: application/json

{
  "alert_id": "alert-12345",
  "source_ip": "192.168.1.100",
  "destination_ip": "10.0.0.5",
  "file_hash": "d41d8cd98f00b204e9800998ecf8427e"
}
```

---

### SOAR Playbooks

#### Execute Playbook

```http
POST /playbooks/execute
Authorization: Bearer <token>
Content-Type: application/json

{
  "playbook_name": "malware_response",
  "context": {
    "alert": {
      "alert_id": "alert-12345",
      "title": "Malware Detected",
      "severity": "critical",
      "file_hash": "d41d8cd98f00b204e9800998ecf8427e",
      "source_ip": "192.168.1.100",
      "hostname": "workstation-01"
    }
  }
}
```

Response:

```json
{
  "execution_id": "exec-uuid-1234",
  "playbook_name": "malware_response",
  "status": "completed",
  "started_at": "2025-11-25T10:30:00Z",
  "completed_at": "2025-11-25T10:32:15Z",
  "steps": [
    {
      "name": "Enrich File Hash",
      "action": "enrich_ioc",
      "status": "success",
      "result": {...}
    }
  ]
}
```

#### Create Playbook Template

```http
POST /playbooks/create-template
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "my_custom_playbook",
  "description": "Custom response playbook"
}
```

---

### Machine Learning

#### Detect Anomaly

```http
POST /ml/anomaly/detect
Authorization: Bearer <token>
Content-Type: application/json

{
  "severity": "high",
  "description": "Unusual network traffic pattern",
  "rule_level": 12,
  "tags": ["network", "anomaly"],
  "timestamp": "2025-11-25T10:30:00Z"
}
```

Response:

```json
{
  "is_anomaly": true,
  "anomaly_score": 0.89,
  "threshold": 0.85
}
```

#### Classify Alert

```http
POST /ml/classify
Authorization: Bearer <token>
Content-Type: application/json

{
  "severity": "high",
  "description": "Multiple failed login attempts",
  "source_ip": "192.168.1.100",
  "timestamp": "2025-11-25T10:30:00Z"
}
```

Response:

```json
{
  "classification": "brute_force",
  "confidence": 0.92,
  "threshold": 0.75
}
```

---

### Correlation Engine

#### Correlate Event

```http
POST /correlation/correlate
Authorization: Bearer <token>
Content-Type: application/json

{
  "event": {
    "source_ip": "192.168.1.100",
    "event_type": "failed_login",
    "timestamp": "2025-11-25T10:30:00Z"
  },
  "correlation_key": "192.168.1.100"
}
```

Response:

```json
{
  "incidents": [
    {
      "rule_id": "rule_1",
      "rule_name": "Multiple Failed Logins",
      "correlation_key": "192.168.1.100",
      "event_count": 5,
      "severity": "high",
      "detected_at": "2025-11-25T10:30:00Z"
    }
  ],
  "count": 1
}
```

#### Get Correlation Statistics

```http
GET /correlation/statistics
Authorization: Bearer <token>
```

Response:

```json
{
  "total_correlation_keys": 25,
  "total_buffered_events": 150,
  "active_rules": 10,
  "window_seconds": 300,
  "threshold": 3
}
```

#### Add Correlation Rule

```http
POST /correlation/rules
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Brute Force Detection",
  "description": "Detect multiple failed login attempts",
  "conditions": {
    "event_type": "failed_login"
  },
  "time_window": 300,
  "threshold": 5,
  "severity": "high"
}
```

---

### Alert Management

#### List Alerts

```http
GET /alerts?status=open&severity=high&limit=100
Authorization: Bearer <token>
```

**Query Parameters:**

- `status` (string): Filter by status (open, investigating, closed)
- `severity` (string): Filter by severity
- `limit` (int): Maximum results

#### Get Alert Details

```http
GET /alerts/{alert_id}
Authorization: Bearer <token>
```

#### Update Alert Status

```http
PUT /alerts/{alert_id}/status
Authorization: Bearer <token>
Content-Type: application/json

{
  "new_status": "investigating"
}
```

---

### Case Management

#### List Cases

```http
GET /cases?status=open&limit=100
Authorization: Bearer <token>
```

**Query Parameters:**

- `status` (string): Filter by status
- `limit` (int): Maximum results

---

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Invalid request parameters"
}
```

### 401 Unauthorized

```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden

```json
{
  "detail": "Admin privileges required"
}
```

### 404 Not Found

```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

- Default: 60 requests per minute
- Burst: 100 requests
- Headers returned:
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`

---

## Pagination

For endpoints that support pagination:

```http
GET /alerts?page=1&per_page=50
```

Response includes:

```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total": 500,
    "pages": 10
  }
}
```

---

## WebSocket Support (Future)

Real-time alert streaming:

```javascript
ws://localhost:8000/ws/alerts?token=<your-token>
```

---

## SDKs & Libraries

### Python Client Example

```python
import requests

class SOCAutomationClient:
    def __init__(self, base_url, username, password):
        self.base_url = base_url
        self.token = self._login(username, password)

    def _login(self, username, password):
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            data={"username": username, "password": password}
        )
        return response.json()["access_token"]

    def get_alerts(self, time_range=24):
        response = requests.get(
            f"{self.base_url}/api/siem/alerts",
            params={"time_range": time_range},
            headers={"Authorization": f"Bearer {self.token}"}
        )
        return response.json()

# Usage
client = SOCAutomationClient(
    "http://localhost:8000",
    "analyst",
    "password"
)
alerts = client.get_alerts()
```

---

For interactive API documentation, visit:

- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc
