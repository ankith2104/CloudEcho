import json
import time
import requests
import random
import os
from datetime import datetime
from threading import Thread, Lock

# Load config
with open('config/cloud_config.json') as f:
    CLOUD_CONFIG = json.load(f)

with open('config/monitor_config.json') as f:
    MONITOR_CONFIG = json.load(f)

# Health & state tracking
health_status = {cloud: False for cloud in CLOUD_CONFIG}
latencies = {cloud: 0 for cloud in CLOUD_CONFIG}
request_counts = {cloud: 0 for cloud in CLOUD_CONFIG}
lock = Lock()

def health_check():
    while True:
        for cloud, config in CLOUD_CONFIG.items():
            try:
                start = time.time()
                resp = requests.get(f"{config['endpoint']}/health", timeout=3)
                latency = (time.time() - start) * 1000
                healthy = (resp.status_code == 200 and latency < MONITOR_CONFIG['latency_threshold_ms'])
                with lock:
                    health_status[cloud] = healthy
                    latencies[cloud] = round(latency, 2)
            except:
                with lock:
                    health_status[cloud] = False
                    latencies[cloud] = float('inf')
        time.sleep(MONITOR_CONFIG['health_check_interval'])

def get_healthy_instances():
    with lock:
        return [c for c in CLOUD_CONFIG if health_status[c]]

def route_request():
    healthy = get_healthy_instances()
    if not healthy:
        print("❌ ERROR: No healthy instances available!")
        return None

    # Round-robin: pick least used
    target = min(healthy, key=lambda x: request_counts[x])
    
    try:
        start = time.time()
        resp = requests.get(f"{CLOUD_CONFIG[target]['endpoint']}/service", timeout=5)
        latency = (time.time() - start) * 1000
        
        with lock:
            request_counts[target] += 1
        
        data = resp.json()
        cloud_name = CLOUD_CONFIG[target].get('cloud', target.upper())
        
        return {
            'cloud': cloud_name,
            'message': data.get('message', 'No message'),
            'host': data.get('host', 'unknown'),
            'latency_ms': round(latency, 2),
            'target': target
        }
        
    except Exception as e:
        with lock:
            health_status[target] = False
        print(f"⚠️  Failed to reach {target}: {e}")
        return None

def print_status():
    os.system('cls' if os.name == 'nt' else 'clear')  # Clear terminal
    print("="*60)
    print("🌐 MULTI-CLOUD HEALTH MONITOR (TERMINAL MODE)")
    print("="*60)
    
    with lock:
        for cloud in CLOUD_CONFIG:
            status = "✅ UP" if health_status[cloud] else "❌ DOWN"
            latency = latencies[cloud] if latencies[cloud] != float('inf') else "N/A"
            reqs = request_counts[cloud]
            name = CLOUD_CONFIG[cloud].get('cloud', cloud.upper())
            print(f"{name:8} | {status:8} | Latency: {latency:6} ms | Requests: {reqs}")
    
    print("-"*60)

def main():
    # Start health checker
    Thread(target=health_check, daemon=True).start()
    
    print("🚀 Starting Multi-Cloud Health Monitor (Terminal Mode)...")
    print("Press Ctrl+C to stop.\n")
    time.sleep(3)
    
    # Main loop
    request_id = 1
    while True:
        print_status()
        
        result = route_request()
        if result:
            print(f"[{request_id:03}] ➡️  Routed to {result['cloud']} ({result['host']})")
            print(f"      💬 {result['message']}")
            print(f"      ⏱️  Latency: {result['latency_ms']} ms\n")
        else:
            print("[ERROR] Skipping request due to no healthy instances.\n")
        
        request_id += 1
        time.sleep(3)  # Wait 3 seconds between requests

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑  Health monitor stopped.")