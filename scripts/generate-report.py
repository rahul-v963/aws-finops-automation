import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_ROOT / "reports" / "finops-summary.json"

POLICIES = [
    {
        "folder": "reports/ebs-dryrun/unused-ebs-volumes",
        "recommendation": (
            "Review unattached EBS volumes. Verify ownership and backup "
            "requirements before considering deletion."
        ),
    },
    {
        "folder": "reports/ebs-snapshots-dryrun/old-ebs-snapshots",
        "recommendation": (
            "Review snapshots older than 90 days. Check retention, "
            "recovery and compliance requirements before deletion."
        ),
    },
    {
        "folder": "reports/idle-ec2-dryrun/low-cpu-ec2-instances",
        "recommendation": (
            "Review low-CPU EC2 instances. Assess memory, network, "
            "disk I/O and workload requirements before rightsizing."
        ),
    },
]


def load_policy_result(policy_config):
    folder = PROJECT_ROOT / policy_config["folder"]
    metadata_file = folder / "metadata.json"
    resources_file = folder / "resources.json"

    if not metadata_file.exists():
        raise FileNotFoundError(f"Missing file: {metadata_file}")

    if not resources_file.exists():
        raise FileNotFoundError(f"Missing file: {resources_file}")

    metadata = json.loads(metadata_file.read_text())
    resources = json.loads(resources_file.read_text())

    policy = metadata.get("policy", {})
    execution = metadata.get("execution", {})
    config = metadata.get("config", {})

    start_time = execution.get("start")
    execution_time = None

    if start_time is not None:
        execution_time = datetime.fromtimestamp(
            start_time, timezone.utc
        ).isoformat()

    return {
        "policy_name": policy.get("name", "unknown"),
        "description": policy.get("description", ""),
        "resource_type": policy.get("resource", "unknown"),
        "region": config.get("region", "ap-south-1"),
        "cloud_custodian_version": metadata.get("version", "unknown"),
        "execution_timestamp_utc": execution_time,
        "execution_duration_seconds": execution.get("duration"),
        "matched_resource_count": len(resources),
        "dry_run": True,
        "recommendation": policy_config["recommendation"],
        "estimated_savings": {
            "amount": None,
            "currency": "USD",
            "status": "Not calculated",
        },
    }


def main():
    results = [
        load_policy_result(policy)
        for policy in POLICIES
    ]

    total_matches = sum(
        item["matched_resource_count"] for item in results
    )

    report = {
        "report_name": "AWS FinOps Automation Summary",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "region": "ap-south-1",
        "execution_mode": "dry-run",
        "policy_count": len(results),
        "total_matching_resources": total_matches,
        "policies": results,
        "notes": [
            "This report contains read-only Cloud Custodian dry-run results.",
            "Zero matches do not establish that the account has no AWS costs.",
            "Potential savings have not been calculated.",
            "Review resources and business requirements before remediation.",
        ],
    }

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print("FinOps report generated successfully.")
    print(f"Report location: {REPORT_FILE}")
    print(f"Policies processed: {len(results)}")
    print(f"Total matching resources: {total_matches}")


if __name__ == "__main__":
    main()
