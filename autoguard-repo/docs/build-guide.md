# AutoGuard — AWS Console Build Guide

This is a condensed version of the full build guide. For the detailed click-by-click PDF
(with motive explanations, resume tips, and interview prep), see the project write-up.

## 1. IAM Role
1. Go to **IAM → Policies → Create policy → JSON tab**, paste the contents of
   [`iam/AutoGuard-LeastPrivilege-Policy.json`](../iam/AutoGuard-LeastPrivilege-Policy.json).
2. Name it `AutoGuard-LeastPrivilege-Policy` and create it.
3. Go to **IAM → Roles → Create role → AWS service → Lambda**, attach the policy above,
   name the role `AutoGuard-Lambda-Role`.

## 2. Tag your resources
- EC2 instance: tag `env` = `dev`
- EBS volume: tag `backup` = `true`

## 3. SNS Topic
1. **SNS → Topics → Create topic** (Standard), name it `AutoGuard-Alerts`.
2. Create an **Email** subscription with your address and confirm it from your inbox.
3. Copy the topic's **ARN** — you'll need the full string (starts with `arn:aws:sns:`).

## 4. Deploy the Lambda functions
1. **Lambda → Create function → Author from scratch**, runtime Python 3.12, execution role
   = `AutoGuard-Lambda-Role`.
2. Create `AutoGuard-CostOptimizer` using [`lambda/cost_optimizer/lambda_function.py`](../lambda/cost_optimizer/lambda_function.py).
3. Create `AutoGuard-BackupGovernor` using [`lambda/backup_governor/lambda_function.py`](../lambda/backup_governor/lambda_function.py).
4. On **both** functions: **Configuration → Environment variables** → add
   `SNS_TOPIC_ARN` = the full ARN copied above.
5. On **both** functions: **Configuration → General configuration** → set Timeout to 30 sec.

## 5. EventBridge Schedules
Create three schedules under **EventBridge → Scheduler → Schedules**:

| Name | Cron | Target | Input |
|---|---|---|---|
| `AutoGuard-Stop-8PM` | `0 20 ? * MON-FRI *` | CostOptimizer | `{"action": "stop"}` |
| `AutoGuard-Start-8AM` | `0 8 ? * MON-FRI *` | CostOptimizer | `{"action": "start"}` |
| `AutoGuard-DailyBackup` | `0 2 * * ? *` | BackupGovernor | *(none)* |

## 6. Test
Use the **Test** tab on each Lambda function with a sample event, then confirm results in
EC2 (instance state changed), EBS (new snapshot appears), and your email inbox (SNS alert received).

## 7. Verify logs
**CloudWatch → Log groups → /aws/lambda/AutoGuard-CostOptimizer** (and the BackupGovernor
equivalent) to see the full execution trail.

## 8. Clean up
Terminate the test instance, delete test snapshots, and delete the EventBridge schedules once
you've captured your results and screenshots — this keeps you safely within Free Tier limits.
