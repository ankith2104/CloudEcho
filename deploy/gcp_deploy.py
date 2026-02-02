import os
import time
import json
from google.cloud import compute_v1

def deploy_gcp():
    project_id = os.environ.get("GCP_PROJECT_ID")
    if not project_id:
        raise ValueError("Set GCP_PROJECT_ID environment variable")
    
    zone = "us-central1-a"
    instance_name = "multi-cloud-gcp"
    
    # Startup script
    startup_script = f'''#!/bin/bash
apt-get update
apt-get install -y python3-pip git
git clone https://github.com/ankith2104/CloudEcho.git
cd CloudEcho
pip3 install -r requirements.txt
export CLOUD_PROVIDER=GCP
nohup python3 cloud_instances/instance_app.py > gcp.log 2>&1 &
'''
    
    instance = compute_v1.Instance(
        name=instance_name,
        machine_type=f"zones/{zone}/machineTypes/e2-micro",
        disks=[
            compute_v1.AttachedDisk(
                boot=True,
                auto_delete=True,
                initialize_params=compute_v1.AttachedDiskInitializeParams(
                    source_image="projects/ubuntu-os-cloud/global/images/family/ubuntu-2204-lts"
                )
            )
        ],
        network_interfaces=[
            compute_v1.NetworkInterface(
                network="global/networks/default",
                access_configs=[compute_v1.AccessConfig(name="External NAT")]
            )
        ],
        metadata=compute_v1.Metadata(
            items=[compute_v1.Items(key="startup-script", value=startup_script)]
        )
    )
    
    client = compute_v1.InstancesClient()
    op = client.insert(project=project_id, zone=zone, instance_resource=instance)
    
    print("⏳ Waiting for GCP instance to start...")
    while True:
        result = client.get(project=project_id, zone=zone, instance=instance_name)
        if result.status == compute_v1.Instance.Status.RUNNING.name:
            break
        time.sleep(5)
    
    public_ip = result.network_interfaces[0].access_configs[0].nat_i_p
    endpoint = f"http://{public_ip}:8080"
    print(f"✅ GCP Instance ready: {endpoint}")
    
    return {
        "endpoint": endpoint,
        "instance_id": instance_name,
        "region": "us-central1",
        "cloud": "GCP"
    }

if __name__ == "__main__":
    config = deploy_gcp()
    
    config_path = 'C:/Users/ankit/OneDrive/Desktop/cloudecho/config/cloud_config.json'
    if os.path.exists(config_path):
        with open(config_path) as f:
            cloud_config = json.load(f)
    else:
        cloud_config = {}
    
    cloud_config['gcp'] = config
    with open(config_path, 'w') as f:
        json.dump(cloud_config, f, indent=2)
    
    print("💾 GCP config saved to cloud_config.json")