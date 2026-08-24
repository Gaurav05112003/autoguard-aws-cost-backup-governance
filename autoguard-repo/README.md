# AutoGuard — Automated Cost & Backup Governance System for AWS

AutoGuard is a serverless automation system that solves two problems every AWS team deals with:
**wasted spend on idle non-production infrastructure**, and **inconsistent, manual backups**.

It automatically stops and starts tagged dev/test EC2 instances outside business hours, and
automatically snapshots and retires tagged EBS volumes on a schedule — all under a custom
least-privilege IAM role, with full observability through CloudWatch Logs and email alerts via SNS.

## Why this project exists

Most beginner AWS portfolios stop at "I launched an EC2 instance." That proves you can click
buttons — not that you understand how real infrastructure teams operate. AutoGuard was built to
demonstrate three things that actually matter in production environments:

- **Event-driven automation** — nothing runs manually; everything is triggered on a schedule.
- **Least-privilege security** — the Lambda functions can only do exactly what they need to, nothing more.
- **Cost and disaster-recovery thinking** — tagging-based governance that scales to any number of resources.

## Architecture

```mermaid
flowchart LR
    EB1[EventBridge Schedule<br/>Stop @ 8 PM] --> L1[Lambda: CostOptimizer]
    EB2[EventBridge Schedule<br/>Start @ 8 AM] --> L1
    EB3[EventBridge Schedule<br/>Daily @ 2 AM] --> L2[Lambda: BackupGovernor]

    L1 -->|tag:env=dev| EC2[EC2 Instances]
    L2 -->|tag:backup=true| EBS[EBS Volumes]
    L2 --> SNAP[Create/Delete Snapshots]

    L1 --> SNS[SNS Topic: AutoGuard-Alerts]
    L2 --> SNS
    SNS --> EMAIL[Email Notification]

    L1 -.-> CW[CloudWatch Logs]
    L2 -.-> CW

    IAM[Custom Least-Privilege IAM Role] -.->|scopes| L1
    IAM -.->|scopes| L2
```

## How it works

| Component | Purpose |
|---|---|
| **Lambda: CostOptimizer** | Finds EC2 instances tagged `env=dev` and stops/starts them based on schedule |
| **Lambda: BackupGovernor** | Snapshots EBS volumes tagged `backup=true` daily, deletes snapshots older than 7 days |
| **EventBridge Schedules** | Triggers CostOptimizer at 8 PM (stop) and 8 AM (start) on weekdays; triggers BackupGovernor daily at 2 AM |
| **IAM Role** | Custom policy scoped to only EC2 start/stop/describe, EBS snapshot/delete/describe, SNS publish, and log writes — no `AdministratorAccess` |
| **SNS Topic** | Sends an email summary after every run (instances stopped/started, snapshots created/deleted) |
| **CloudWatch Logs** | Full audit trail of every automated action taken |

## Repository structure

```
autoguard/
├── lambda/
│   ├── cost_optimizer/
│   │   └── lambda_function.py      # Stops/starts tagged EC2 instances
│   └── backup_governor/
│       └── lambda_function.py      # Snapshots/cleans up tagged EBS volumes
├── iam/
│   └── AutoGuard-LeastPrivilege-Policy.json   # Custom scoped IAM policy
├── docs/
│   └── build-guide.md              # Full click-by-click AWS Console walkthrough
└── README.md
```

## Tech stack

`AWS Lambda` `Amazon EventBridge` `Amazon EC2` `Amazon EBS` `Amazon SNS` `Amazon CloudWatch` `IAM` `Python 3.12` `boto3`

## Setup

A full click-by-click AWS Console walkthrough — including IAM role creation, EC2/EBS tagging,
SNS topic setup, Lambda deployment, and EventBridge scheduling — is documented in
[`docs/build-guide.md`](docs/build-guide.md).

Quick summary:
1. Create the least-privilege IAM role using [`iam/AutoGuard-LeastPrivilege-Policy.json`](iam/AutoGuard-LeastPrivilege-Policy.json)
2. Tag an EC2 instance with `env=dev` and its EBS volume with `backup=true`
3. Create an SNS topic and subscribe your email
4. Deploy both functions from [`lambda/`](lambda/), setting `SNS_TOPIC_ARN` as an environment variable on each
5. Create three EventBridge schedules (stop, start, daily backup) pointing at the two functions

## Results

> Replace with your own measured numbers after running AutoGuard for a few days.

- Reduced non-production EC2 runtime by **~76%** by limiting active hours to weekday business hours only
- Achieved a **24-hour Recovery Point Objective (RPO)** for tagged volumes with zero manual backup effort
- Full audit trail of every stop/start/snapshot/delete action via CloudWatch Logs and email alerts

## Screenshots

> Add screenshots of your CloudWatch Logs, SNS emails, and the EC2/EBS console showing tagged
> resources here to make the repo more credible to anyone reviewing it.

## Author

Built by Gaurav Singh Gehlod as a portfolio project demonstrating AWS automation, IAM security design,
and cost/DR governance thinking.
