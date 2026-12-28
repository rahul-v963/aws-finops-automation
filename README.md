# AWS FinOps Automation with Cloud Custodian

Automated AWS cost-optimization discovery using Cloud Custodian, Python and GitHub Actions.

The project identifies potentially underutilized or unused AWS resources and generates a consolidated FinOps review report. It uses read-only execution to avoid unintended infrastructure changes.

## Project Objectives

- Identify unattached EBS volumes.
- Identify EBS snapshots older than 90 days.
- Identify running EC2 instances with low average CPU utilization.
- Automate policy execution using GitHub Actions.
- Authenticate securely to AWS using OpenID Connect (OIDC).
- Generate a consolidated JSON FinOps report.
- Provide actionable recommendations for cost-optimization reviews.

## Architecture and Technologies

| Component | Technology |
|---|---|
| Cloud platform | AWS |
| Resource discovery | Cloud Custodian |
| Automation | GitHub Actions |
| Authentication | GitHub OIDC |
| Identity management | AWS IAM |
| Reporting | Python |
| Report format | JSON |
| Version control | Git and GitHub |

## Cloud Custodian Policies

Three read-only policies are implemented:

| Policy | Purpose |
|---|---|
| `unused-ebs-volumes` | Identify unattached EBS volumes |
| `old-ebs-snapshots` | Identify snapshots older than 90 days |
| `low-cpu-ec2-instances` | Identify running EC2 instances with low average CPU utilization |

All policies are validated and executed using Cloud Custodian dry-run mode.

## GitHub Actions Automation

The workflow supports manual execution and scheduled execution.

**Workflow:** `.github/workflows/finops-scan.yml`

Execution steps:

1. Checkout the repository.
2. Configure Python.
3. Install Cloud Custodian.
4. Authenticate to AWS using GitHub OIDC.
5. Verify the AWS identity.
6. Validate all Cloud Custodian policies.
7. Execute read-only dry-run scans.
8. Generate the consolidated FinOps report.
9. Upload the report as a GitHub Actions artifact.

### Secure AWS Authentication

GitHub Actions assumes an AWS IAM role using OIDC.

Security characteristics:

- No long-lived AWS access keys stored in GitHub.
- IAM role restricted to the repository and main branch.
- Read-only AWS permissions for resource discovery and CloudWatch metrics.
- No infrastructure modification or deletion permissions.

## FinOps Reporting Engine

A Python-based reporting engine consolidates Cloud Custodian execution results.

**Capabilities:**

- Reads Cloud Custodian `metadata.json` and `resources.json` files.
- Extracts policy execution details, AWS resource types and execution durations.
- Counts resources matching each policy.
- Generates actionable FinOps review recommendations.
- Produces a consolidated JSON report.
- Separates resource findings from estimated cost savings.

### Current Validation Results

AWS region: `ap-south-1`

| Policy | Matching resources |
|---|---:|
| Unattached EBS volumes | 0 |
| EBS snapshots older than 90 days | 0 |
| Low-CPU EC2 instances | 0 |
| **Total** | **0** |

| Metric | Result |
|---|---|
| Policies executed | 3 |
| Execution mode | Dry-run |
| Cloud Custodian version | 0.9.53 |
| Estimated savings | Not calculated |

No matching resources were detected in the scanned region during these executions.

Zero matches do not establish that the AWS account has no costs. Savings have not been calculated, and no AWS resources were modified or deleted.

### Generate the Report Locally

```bash
python scripts/generate-report.py
```

**Output:** `reports/finops-summary.json`

### GitHub Actions Artifact

The workflow uploads the report as:

`aws-finops-summary`

The artifact is retained for 14 days and can be downloaded from a successful GitHub Actions workflow run.

## Unit Testing

The reporting engine includes automated Python unit tests.

Run:

```bash
python -m unittest discover -s tests -v
```

The tests cover report generation, resource counts, empty resource results and missing metadata handling.

## Repository Structure

```text
aws-finops-automation/
├── .github/
│   └── workflows/
│       └── finops-scan.yml
├── policies/
│   ├── unused-ebs-volumes.yml
│   ├── old-ebs-snapshots.yml
│   └── idle-ec2-instances.yml
├── scripts/
│   └── generate-report.py
├── reports/
│   └── finops-summary.json
├── tests/
│   └── test_generate_report.py
├── docs/
│   └── screenshots/
├── requirements.txt
└── README.md
```

## Safety and Cost Considerations

- All current Cloud Custodian scans use dry-run mode.
- No automated deletion, stopping or modification actions are configured.
- EBS snapshots require retention, recovery and compliance review before deletion.
- Low CPU utilization alone is insufficient to justify EC2 rightsizing.
- Estimated savings are not claimed without validated pricing and usage data.
- The project avoids provisioning additional always-on AWS infrastructure.

## Future Enhancements

- AWS Cost Explorer integration for actual cost and usage analysis.
- Resource-level cost estimation using validated AWS pricing data.
- Enhanced FinOps reporting and historical trend analysis.
- Approval-based remediation workflows.
- Additional resource policies and cost-optimization recommendations.

## Project Status

**Completed:**
- Three Cloud Custodian policies.
- Local policy validation and dry-run execution.
- Python consolidated reporting engine.
- Python unit tests.
- GitHub Actions automation.
- GitHub OIDC authentication with AWS.
- Successful automated workflow execution.
- JSON report artifact generation.

**Next phase:** Enhanced cost analysis and approval-based remediation design.
