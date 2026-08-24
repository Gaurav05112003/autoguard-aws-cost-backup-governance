import boto3
import os

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

def lambda_handler(event, context):
    action = event.get('action', 'stop')  # 'stop' or 'start'

    reservations = ec2.describe_instances(
        Filters=[
            {'Name': 'tag:env', 'Values': ['dev']},
            {'Name': 'instance-state-name',
             'Values': ['running'] if action == 'stop' else ['stopped']}
        ]
    )['Reservations']

    instance_ids = [i['InstanceId'] for r in reservations for i in r['Instances']]

    if not instance_ids:
        message = f"AutoGuard CostOptimizer: no instances needed to {action}."
    else:
        if action == 'stop':
            ec2.stop_instances(InstanceIds=instance_ids)
        else:
            ec2.start_instances(InstanceIds=instance_ids)
        message = f"AutoGuard CostOptimizer: {action} triggered for {len(instance_ids)} instance(s): {instance_ids}"

    sns.publish(TopicArn=SNS_TOPIC_ARN, Subject='AutoGuard Cost Report', Message=message)
    print(message)
    return {'statusCode': 200, 'body': message}
