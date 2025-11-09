import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import sys
import time

REGION = "ap-south-1"
DB_INSTANCE_ID = "database"


def start_rds_instance(rds_client, db_instance_id):
    """Start an RDS instance"""
    try:
        print(f"Starting RDS instance {db_instance_id}...")
        response = rds_client.start_db_instance(DBInstanceIdentifier=db_instance_id)
        status = response['DBInstance']['DBInstanceStatus']
        print(f" Start request sent successfully!")
        print(f"   Current status: {status}")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_msg = e.response['Error']['Message']
        
        if error_code == 'InvalidDBInstanceState':
            print(f" Instance is not in a valid state to start: {error_msg}")
        else:
            print(f" Error starting instance: {error_msg}")
        return False

def stop_rds_instance(rds_client, db_instance_id):
    """Stop an RDS instance"""
    try:
        print(f"Stopping RDS instance {db_instance_id}...")
        response = rds_client.stop_db_instance(DBInstanceIdentifier=db_instance_id)
        status = response['DBInstance']['DBInstanceStatus']
        print(f"Stop request sent successfully!")
        print(f"   Current status: {status}")
        print(f"  Note: RDS instances automatically start after 7 days")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_msg = e.response['Error']['Message']
        
        if error_code == 'InvalidDBInstanceState':
            print(f" Instance is not in a valid state to stop: {error_msg}")
        else:
            print(f"Error stopping instance: {error_msg}")
        return False

def reboot_rds_instance(rds_client, db_instance_id):
    """Reboot an RDS instance"""
    try:
        print(f"Rebooting RDS instance {db_instance_id}...")
        response = rds_client.reboot_db_instance(DBInstanceIdentifier=db_instance_id)
        status = response['DBInstance']['DBInstanceStatus']
        print(f" Reboot request sent successfully!")
        print(f"   Current status: {status}")
        return True
    except ClientError as e:
        print(f" Error rebooting instance: {e.response['Error']['Message']}")
        return False

def get_rds_status(rds_client, db_instance_id):
    """Get detailed status of the RDS instance"""
    try:
        response = rds_client.describe_db_instances(DBInstanceIdentifier=db_instance_id)
        db_instance = response['DBInstances'][0]
        
        status = db_instance['DBInstanceStatus']
        engine = db_instance['Engine']
        engine_version = db_instance['EngineVersion']
        instance_class = db_instance['DBInstanceClass']
        storage = db_instance['AllocatedStorage']
        endpoint = db_instance.get('Endpoint', {})
        
        print(f"\n{'='*60}")
        print(f"RDS Instance Details: {db_instance_id}")
        print(f"{'='*60}")
        print(f"Status:           {status}")
        print(f"Engine:           {engine} {engine_version}")
        print(f"Instance Class:   {instance_class}")
        print(f"Storage:          {storage} GB")
        
        if endpoint:
            print(f"Endpoint:         {endpoint.get('Address', 'N/A')}")
            print(f"Port:             {endpoint.get('Port', 'N/A')}")
        else:
            print(f"Endpoint:         Not available (instance may be stopped)")
        
        print(f"Multi-AZ:         {db_instance.get('MultiAZ', False)}")
        print(f"{'='*60}\n")
        
        return status
    except ClientError as e:
        print(f" Error getting instance status: {e.response['Error']['Message']}")
        return None

def list_rds_instances(rds_client):
    """List all RDS instances in the region"""
    try:
        print(f"\n{'='*60}")
        print(f"RDS Instances in {REGION}")
        print(f"{'='*60}")
        
        response = rds_client.describe_db_instances()
        
        if not response['DBInstances']:
            print("No RDS instances found in this region.")
            return
        
        for db in response['DBInstances']:
            db_id = db['DBInstanceIdentifier']
            status = db['DBInstanceStatus']
            engine = db['Engine']
            instance_class = db['DBInstanceClass']
            
            print(f"\n {db_id}")
            print(f"   Status: {status}")
            print(f"   Engine: {engine}")
            print(f"   Class:  {instance_class}")
        
        print(f"\n{'='*60}\n")
        
    except ClientError as e:
        print(f" Error listing instances: {e.response['Error']['Message']}")

def create_snapshot(rds_client, db_instance_id):
    """Create a manual snapshot of the RDS instance"""
    try:
        snapshot_id = f"{db_instance_id}-snapshot-{int(time.time())}"
        print(f"Creating snapshot: {snapshot_id}...")
        
        response = rds_client.create_db_snapshot(
            DBSnapshotIdentifier=snapshot_id,
            DBInstanceIdentifier=db_instance_id
        )
        
        status = response['DBSnapshot']['Status']
        print(f" Snapshot creation initiated!")
        print(f"   Snapshot ID: {snapshot_id}")
        print(f"   Status: {status}")
        return True
    except ClientError as e:
        print(f" Error creating snapshot: {e.response['Error']['Message']}")
        return False

def main():
    # Initialize RDS client
    try:
        rds = boto3.client('rds', region_name=REGION)
        print(f" Connected to AWS RDS in region: {REGION}")
        
    except NoCredentialsError:
        print(" AWS credentials not found!")
        print("\nPlease configure AWS credentials using one of these methods:")
        print("1. Run: aws configure")
        print("2. Set environment variables: AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
        print("3. Create ~/.aws/credentials file")
        sys.exit(1)
    except Exception as e:
        print(f" Error connecting to AWS: {str(e)}")
        sys.exit(1)

    # Menu
    while True:
        print("\n" + "="*60)
        print("RDS Instance Manager")
        print("="*60)
        print("1. Start RDS instance")
        print("2. Stop RDS instance")
        print("3. Reboot RDS instance")
        print("4. Check instance status")
        print("5. List all RDS instances")
        print("6. Create manual snapshot")
        print("7. Exit")
        print("="*60)
        
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            start_rds_instance(rds, DB_INSTANCE_ID)
            
        elif choice == "2":
            confirm = input(f"  Are you sure you want to stop {DB_INSTANCE_ID}? (yes/no): ")
            if confirm.lower() == 'yes':
                stop_rds_instance(rds, DB_INSTANCE_ID)
            else:
                print("Operation cancelled.")
                
        elif choice == "3":
            confirm = input(f"  Are you sure you want to reboot {DB_INSTANCE_ID}? (yes/no): ")
            if confirm.lower() == 'yes':
                reboot_rds_instance(rds, DB_INSTANCE_ID)
            else:
                print("Operation cancelled.")
                
        elif choice == "4":
            get_rds_status(rds, DB_INSTANCE_ID)
            
        elif choice == "5":
            list_rds_instances(rds)
            
        elif choice == "6":
            confirm = input(f"Create snapshot of {DB_INSTANCE_ID}? (yes/no): ")
            if confirm.lower() == 'yes':
                create_snapshot(rds, DB_INSTANCE_ID)
            else:
                print("Operation cancelled.")
                
        elif choice == "7":
            print(" Exiting...")
            sys.exit(0)
            
        else:
            print(" Invalid input. Please enter a number between 1 and 7.")

if __name__ == "__main__":
    main()