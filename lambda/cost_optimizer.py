import boto3
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2 = boto3.client("ec2")

ENVIRONMENT_TAG = os.environ.get(
    "ENVIRONMENT_TAG",
    "Development"
)

AUTO_SCHEDULE_TAG = os.environ.get(
    "AUTO_SCHEDULE_TAG",
    "true"
)


def get_eligible_instances(state):
    """
    Find EC2 instances that match the required
    cost optimization tags and requested state.
    """

    response = ec2.describe_instances(
        Filters=[
            {
                "Name": "instance-state-name",
                "Values": [state]
            },
            {
                "Name": "tag:Environment",
                "Values": [ENVIRONMENT_TAG]
            },
            {
                "Name": "tag:AutoSchedule",
                "Values": [AUTO_SCHEDULE_TAG]
            }
        ]
    )

    instance_ids = []

    for reservation in response.get("Reservations", []):
        for instance in reservation.get("Instances", []):
            instance_ids.append(instance["InstanceId"])

    return instance_ids


def lambda_handler(event, context):

    action = event.get("action", "stop").lower()

    logger.info("========================================")
    logger.info("Automated AWS Cost Optimizer started")
    logger.info("Requested action: %s", action)
    logger.info("Environment tag: %s", ENVIRONMENT_TAG)
    logger.info("AutoSchedule tag: %s", AUTO_SCHEDULE_TAG)

    if action == "stop":

        instance_ids = get_eligible_instances("running")

        if instance_ids:

            logger.info(
                "Eligible instances found: %s",
                instance_ids
            )

            ec2.stop_instances(
                InstanceIds=instance_ids
            )

            logger.info(
                "Stop request sent successfully."
            )

        else:

            logger.info(
                "No eligible running instances found."
            )

    elif action == "start":

        instance_ids = get_eligible_instances("stopped")

        if instance_ids:

            logger.info(
                "Eligible instances found: %s",
                instance_ids
            )

            ec2.start_instances(
                InstanceIds=instance_ids
            )

            logger.info(
                "Start request sent successfully."
            )

        else:

            logger.info(
                "No eligible stopped instances found."
            )

    else:

        logger.warning(
            "Invalid action received: %s",
            action
        )

    logger.info(
        "Automated AWS Cost Optimizer completed."
    )
    logger.info("========================================")

    return {
        "statusCode": 200,
        "action": action
    }