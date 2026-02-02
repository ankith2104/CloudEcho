import boto3
import json
import os

def get_or_create_security_group(ec2_client, ec2_resource, group_name, region):
    """Create security group if it doesn't exist, return its ID"""
    try:
        # Try to find existing group by name
        response = ec2_client.describe_security_groups(
            Filters=[{'Name': 'group-name', 'Values': [group_name]}]
        )
        if response['SecurityGroups']:
            sg_id = response['SecurityGroups'][0]['GroupId']
            print(f"✅ Found existing security group: {sg_id}")
            return sg_id
    except Exception as e:
        print(f"Info: Security group not found (this is OK): {e}")

    # Create new security group
    print(f"🛠️  Creating security group '{group_name}'...")
    try:
        sg = ec2_resource.create_security_group(
            GroupName=group_name,
            Description='Multi-Cloud LB: Allow HTTP (8080) and SSH (22)',
            TagSpecifications=[{
                'ResourceType': 'security-group',
                'Tags': [{'Key': 'Name', 'Value': group_name}]
            }]
        )
        sg_id = sg.id

        # Add inbound rules
        sg.authorize_ingress(
            IpPermissions=[
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 22,
                    'ToPort': 22,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                },
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 8080,
                    'ToPort': 8080,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                }
            ]
        )
        print(f"✅ Created security group: {sg_id}")
        return sg_id
    except Exception as e:
        if "InvalidGroup.Duplicate" in str(e):
            # Race condition: another process created it
            response = ec2_client.describe_security_groups(
                Filters=[{'Name': 'group-name', 'Values': [group_name]}]
            )
            sg_id = response['SecurityGroups'][0]['GroupId']
            print(f"🔁 Security group created concurrently: {sg_id}")
            return sg_id
        else:
            raise e

def deploy_aws():
    region = 'us-east-1'
    ec2_client = boto3.client('ec2', region_name=region)
    ec2_resource = boto3.resource('ec2', region_name=region)

    # Get or create security group
    sg_id = get_or_create_security_group(ec2_client, ec2_resource, 'multi-cloud-sg', region)

    # User data script to set up the instance
    user_data = '''#!/bin/bash
apt-get update
apt-get install -y python3-pip git
git clone https://github.com/ankith2104/CloudEcho.git
cd CloudEcho
pip3 install -r requirements.txt
export CLOUD_PROVIDER=AWS
nohup python3 cloud_instances/instance_app.py > aws.log 2>&1 &
'''

    print("🚀 Launching AWS t3.micro instance...")
    instances = ec2_resource.create_instances(
    ImageId='ami-007855ac798b5175e',  # Ubuntu 22.04 LTS (Free Tier)
    MinCount=1,
    MaxCount=1,
    InstanceType='t3.micro',          
    SecurityGroupIds=[sg_id],
    UserData=user_data,
    TagSpecifications=[{
        'ResourceType': 'instance',
        'Tags': [{'Key': 'Name', 'Value': 'multi-cloud-aws'}]
    }]
)

    instance = instances[0]
    print("⏳ Waiting for instance to be running...")
    instance.wait_until_running()
    instance.reload()

    public_ip = instance.public_ip_address
    endpoint = f"http://{public_ip}:8080"
    print(f"✅ AWS Instance ready: {endpoint}")

    return {
        "endpoint": endpoint,
        "instance_id": instance.id,
        "region": region,
        "cloud": "AWS"
    }

if __name__ == "__main__":
    config = deploy_aws()
    
    config_path = 'C:/Users/ankit/OneDrive/Desktop/cloudecho/config/cloud_config.json'
    
    # Ensure the 'config' directory exists
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    # Load existing config or start fresh
    if os.path.exists(config_path):
        with open(config_path) as f:
            cloud_config = json.load(f)
    else:
        cloud_config = {}
    
    cloud_config['aws'] = config
    with open(config_path, 'w') as f:
        json.dump(cloud_config, f, indent=2)
    
    print("💾 AWS config saved to", config_path)