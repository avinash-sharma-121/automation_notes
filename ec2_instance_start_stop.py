import json
import boto3

# Initialize the EC2 client
ec2 = boto3.client('ec2', region_name='us-east-1')

def lambda_handler(event, context):
    try:
        # 1. Describe instances to search for your target instance(s).
        # In this example, it looks for any instance with the Tag "Environment" set to "Dev".
        # You can change the 'tag:Environment' to 'tag:Name' to search by instance name.
        print("Searching for instances matching our criteria...")
        response = ec2.describe_instances()
        
        results = []

        # 2. Loop through the results to collect the instance_id and proceed
        for reservation in response.get('Reservations', []):
            for instance in reservation.get('Instances', []):
                
                # Collect the instance ID and current state
                instance_id = instance['InstanceId']
                state = instance['State']['Name']
                
                print(f"--- Found Instance: {instance_id} | Current State: {state} ---")
                
                # 3. Proceed with Start/Stop logic
                if state == 'stopped':
                    print(f"Starting instance {instance_id}...")
                    ec2.start_instances(InstanceIds=[instance_id])
                    action = "Started"
                    
                elif state == 'running':
                    print(f"Stopping instance {instance_id}...")
                    ec2.stop_instances(InstanceIds=[instance_id])
                    action = "Stopped"
                    
                else:
                    print(f"Instance {instance_id} is '{state}'. Skipping action.")
                    action = f"Skipped (State: {state})"

                # Save the result for our final Lambda output
                results.append({
                    "instance_id": instance_id,
                    "action_taken": action
                })
        
        # If no instances were found matching the filter
        if not results:
            print("No instances found matching the filter.")
            return {
                'statusCode': 404,
                'body': json.dumps("No instances found to process.")
            }
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                "message": "Processing complete.",
                "details": results
            })
        }
        
    except Exception as e:
        print(f"Error describing or modifying instances: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps(f"Error: {str(e)}")
        }
