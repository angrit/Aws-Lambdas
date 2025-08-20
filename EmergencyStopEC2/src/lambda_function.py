import boto3
import json

def lambda_handler(event, context):
    # ec2_regions = ['ap-southeast-1']
    ec2_regions = boto3.Session().get_available_regions('ec2')
    print(f"Regions ({len(ec2_regions)}): {ec2_regions}")

    total_stopped = 0
    total_instances = 0
    stopped_regions = []
    for region in ec2_regions:
        try:
            ec2 = boto3.client('ec2', region_name=region)

            [num_instances, num_stopped] = region_handler(ec2, region)
            if num_instances > 0:
                stopped_regions.append(f"{region}: stopped {num_stopped} of {num_instances}")

            total_stopped += num_stopped
            total_instances += num_instances
        except Exception as e:
            print(f"{region} Error: {e}")

    return {
        'statusCode': 200,
        'body': json.dumps({
            'summary': f'Total: stopped={total_stopped} of {total_instances} instances',
            'regions': stopped_regions
            })
    }
    
def region_handler(ec2, region):
    try:
        # Get all running instances
        response = ec2.describe_instances(
            Filters=[
                {'Name': 'instance-state-name', 'Values': ['running']}
            ]
        )

        instance_ids = []
        for reservation in response['Reservations']:
            for instance in reservation['Instances']:
                instance_ids.append(instance['InstanceId'])
        print(f"{region}: Instance IDs = {instance_ids}")

        stopped_instances = 0
        if instance_ids:
            # Stop all running instances
            resp = ec2.stop_instances(InstanceIds=instance_ids)
            for instance in resp['StoppingInstances']:
                print(f"Stopping instance {instance['InstanceId']}: {instance['CurrentState']['Name']}")
                stopped_instances += 1
            print(f"{region}: Stopped instances: {instance_ids}")
        else:
            print(f"{region}: No running instances found.")

        return [len(instance_ids), stopped_instances]

    except Exception as e:
        print(f"{region} Error: {e}")
        return [0, 0]
