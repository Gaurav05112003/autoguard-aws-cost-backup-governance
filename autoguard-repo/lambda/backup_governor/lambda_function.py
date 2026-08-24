import boto3
import os
from datetime import datetime, timezone, timedelta

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']
RETENTION_DAYS = 7

def lambda_handler(event, context):
    volumes = ec2.describe_volumes(
        Filters=[{'Name': 'tag:backup', 'Values': ['true']}]
    )['Volumes']

    created = []
    for vol in volumes:
        snap = ec2.create_snapshot(
            VolumeId=vol['VolumeId'],
            Description=f"AutoGuard automated snapshot of {vol['VolumeId']}",
            TagSpecifications=[{
                'ResourceType': 'snapshot',
                'Tags': [{'Key': 'CreatedBy', 'Value': 'AutoGuard'}]
            }]
        )
        created.append(snap['SnapshotId'])

    old_snapshots = ec2.describe_snapshots(
        OwnerIds=['self'],
        Filters=[{'Name': 'tag:CreatedBy', 'Values': ['AutoGuard']}]
    )['Snapshots']

    cutoff = datetime.now(timezone.utc) - timedelta(days=RETENTION_DAYS)
    deleted = []
    for snap in old_snapshots:
        if snap['StartTime'] < cutoff:
            ec2.delete_snapshot(SnapshotId=snap['SnapshotId'])
            deleted.append(snap['SnapshotId'])

    message = (f"AutoGuard BackupGovernor: created {len(created)} snapshot(s) {created}. "
               f"Deleted {len(deleted)} expired snapshot(s) {deleted}.")
    sns.publish(TopicArn=SNS_TOPIC_ARN, Subject='AutoGuard Backup Report', Message=message)
    print(message)
    return {'statusCode': 200, 'body': message}
