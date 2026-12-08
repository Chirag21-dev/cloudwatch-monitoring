import boto3
import gzip
import json
import time
from datetime import datetime,timezone

# Initialize AWS SDK clients
logs_client = boto3.client('logs')
s3_client = boto3.client('s3')

# S3 bucket name
S3_BUCKET_NAME = 'cloudwatchlogs-of-ec2'

# CloudWatch Log Group and Stream
LOG_GROUPS = [
    '/jenkins/agents/system',
    '/jenkins/agents/auth'
]
# LOG_STREAM = 'i-063e788f302fa4d8a'

def lambda_handler(event, context):
    # Get the current timestamp for file naming
    timestamp = time.time()
    file_name = f'logs-{int(timestamp)}.json.gz'
    all_log_events = []
    for log_group in LOG_GROUPS:

        print(f"Fetching logs from: {log_group}")

        paginator = logs_client.get_paginator('filter_log_events')

        # Retrieve events from all streams in this log group
    for page in paginator.paginate(
            logGroupName=log_group,
            startTime=int(time.time() - 86400) * 1000,
            endTime=int(time.time()) * 1000
        ):

        for log_event in page.get('events', []):

    # Get log events from CloudWatch Logs (last 24 hours)
           all_log_events.append({
                    'log_group': log_group,
                    'log_stream': log_event.get('logStreamName'),
                    'timestamp': log_event.get('timestamp'),
                    'message': log_event.get('message'),
                    'ingestion_time': log_event.get('ingestionTime')
                })

    if not all_log_events:
        print("No log events found in the specified time range.")
        return {
            'statusCode': 200,
            'body': 'No logs found'
        }

    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    file_name = f'jenkins-logs-{timestamp}.json.gz'

    # Compress log data to gzip format
    log_data = json.dumps(all_log_events, default=str)
    compressed_log_data = gzip.compress(log_data.encode('utf-8'))

    # Upload compressed log file to S3
    s3_client.put_object(
        Bucket=S3_BUCKET_NAME,
        Key=f'cloudwatch-logs/{file_name}',
        Body=compressed_log_data,
        ContentType='application/gzip'
    )

    return {
        'statusCode': 200,
        'body': json.dumps('Logs exported successfully')
    }
