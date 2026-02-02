# CloudEcho

A real-world multi-cloud health monitor utilizing free-tier AWS and Google Cloud resources, with a local Azure simulation. This command-line engine replaces heavy web dashboards with live heartbeats, failure detection, and cross-cloud latency metrics — delivering total infrastructure observability for $0 and no browser required.


## Features

- **Real AWS deployment**: `t3.micro` EC2 instance (free tier)
- **Real GCP deployment**: `e2-micro` Compute Engine VM (always free)
- **Local Azure simulation**: Runs on `localhost:5003`
- **Terminal-only interface**: No Flask, no browser — pure CLI experience
- **Real-time health monitoring**: Automatic failover on failure
- **Latency-aware routing**: Routes to the healthiest, fastest instance
- **Round-robin distribution**: Fair load across all healthy clouds


## Project Structure

```
CloudEcho/
├── README.md
├── requirements.txt
├── config/
│   ├── cloud_config.json       ← Auto-generated (DO NOT COMMIT)
│   └── monitor_config.json     ← Health check settings
├── cloud_instances/
│   └── instance_app.py         ← Unified app for all clouds
├── deploy/
│   ├── aws_deploy.py           ← Deploys to AWS free tier
│   └── gcp_deploy.py           ← Deploys to GCP free tier
├── terminal.py                 ← Core terminal
├── run_demo.bat                ← One-click demo launcher
├── run_azure_sim.bat           ← Manual Azure simulator
└── .gitignore
```


## Quick Start

### Prerequisites
- Windows 10/11
- Python 3.9+
- Git
- [AWS Account](https://aws.amazon.com/free) (free tier, $100 credit)
- [Google Cloud Account](https://cloud.google.com/free) (free tier, $300 credit)

### 1. Clone & Setup
```cmd
git clone https://github.com/ankith2104/CloudEcho.git
cd CloudEcho
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Deploy to Clouds

#### AWS
```cmd
aws configure  # Use keys from IAM user with EC2FullAccess
python deploy\aws_deploy.py
```

#### GCP
```cmd
gcloud auth login
gcloud auth application-default login  # Critical for Python SDK
gcloud config set project YOUR_PROJECT_ID
python deploy\gcp_deploy.py
```

### 3. Run the Demo
```cmd
run_demo.bat
```

Watch live traffic distribution across **three cloud providers**:

```
============================================================
🌐 MULTI-CLOUD HEALTH MONITOR (TERMINAL MODE)
============================================================
AWS      | ✅ UP     | Latency: 440 ms | Requests: 5
GCP      | ✅ UP     | Latency: 510 ms | Requests: 5
Azure    | ✅ UP     | Latency:   2 ms | Requests: 5
------------------------------------------------------------
[015] ➡️  Routed to GCP (multi-cloud-gcp)
      💬  Hello from GCP!
      ⏱️  Latency: 508.2 ms
```


## Configuration

### `config/monitor_config.json`
```json
{
  "health_check_interval": 10,
  "latency_threshold_ms": 600,
  "fallback_strategy": "round_robin",
  "logging_level": "INFO"
}
```
- **`latency_threshold_ms`**: Max allowed latency (ms). Increase if GCP shows as DOWN.
- **`health_check_interval`**: Seconds between health checks.

### `config/cloud_config.json` (Auto-generated)
Never commit this file. Include in .gitignore
```json
{
  "aws": { "endpoint": "http://34.201.XX.XX:8080" },
  "gcp": { "endpoint": "http://34.171.XX.XX:8080" },
  "azure": { "endpoint": "http://localhost:5003" }
}
```


## Troubleshooting

| Issue | Solution |
|------|--------|
| `GCP ❌ DOWN` but `curl` works | ↑ Increase `latency_threshold_ms` to `600+` |
| `Azure ❌ DOWN` | Run `run_azure_sim.bat` in separate window |
| AWS `AuthFailure` | Re-run `aws configure` with valid keys |
| GCP `DefaultCredentialsError` | Run `gcloud auth application-default login` |
| Port 8080 blocked on GCP | Create firewall rule for `tcp:8080` |



## License

This project is licensed under the **MIT License**.


