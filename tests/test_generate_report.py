import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate-report.py"

spec = importlib.util.spec_from_file_location("generate_report", SCRIPT)
generate_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate_report)


class TestFinOpsReport(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_policy_files(self, folder, name, resource, resources):
        policy_dir = self.root / folder
        policy_dir.mkdir(parents=True)

        metadata = {
            "policy": {
                "name": name,
                "resource": resource,
                "description": "Test policy",
            },
            "version": "0.9.53",
            "execution": {
                "start": 1798436684.0,
                "duration": 0.25,
            },
            "config": {
                "region": "ap-south-1",
            },
        }

        (policy_dir / "metadata.json").write_text(
            json.dumps(metadata)
        )
        (policy_dir / "resources.json").write_text(
            json.dumps(resources)
        )

    def test_load_policy_metadata_and_resource_count(self):
        folder = "test-policy"
        self.create_policy_files(
            folder,
            "test-ebs-policy",
            "aws.ebs",
            [{"VolumeId": "example-1"}, {"VolumeId": "example-2"}],
        )

        policy_config = {
            "folder": folder,
            "recommendation": "Review resources",
        }

        with patch.object(generate_report, "PROJECT_ROOT", self.root):
            result = generate_report.load_policy_result(policy_config)

        self.assertEqual(result["policy_name"], "test-ebs-policy")
        self.assertEqual(result["resource_type"], "aws.ebs")
        self.assertEqual(result["region"], "ap-south-1")
        self.assertEqual(result["matched_resource_count"], 2)
        self.assertTrue(result["dry_run"])

    def test_empty_resources_return_zero_matches(self):
        folder = "empty-policy"
        self.create_policy_files(
            folder,
            "empty-ebs-policy",
            "aws.ebs",
            [],
        )

        policy_config = {
            "folder": folder,
            "recommendation": "Review resources",
        }

        with patch.object(generate_report, "PROJECT_ROOT", self.root):
            result = generate_report.load_policy_result(policy_config)

        self.assertEqual(result["matched_resource_count"], 0)

    def test_missing_metadata_raises_error(self):
        policy_config = {
            "folder": "missing-policy",
            "recommendation": "Review resources",
        }

        with patch.object(generate_report, "PROJECT_ROOT", self.root):
            with self.assertRaises(FileNotFoundError):
                generate_report.load_policy_result(policy_config)

    def test_main_generates_three_policy_report(self):
        folders = [
            "reports/ebs-dryrun/unused-ebs-volumes",
            "reports/ebs-snapshots-dryrun/old-ebs-snapshots",
            "reports/idle-ec2-dryrun/low-cpu-ec2-instances",
        ]

        names = [
            ("unused-ebs-volumes", "aws.ebs"),
            ("old-ebs-snapshots", "aws.ebs-snapshot"),
            ("low-cpu-ec2-instances", "aws.ec2"),
        ]

        for folder, (name, resource) in zip(folders, names):
            self.create_policy_files(folder, name, resource, [])

        output_file = self.root / "finops-summary.json"

        with (
            patch.object(generate_report, "PROJECT_ROOT", self.root),
            patch.object(generate_report, "REPORT_FILE", output_file),
        ):
            generate_report.main()

        report = json.loads(output_file.read_text())

        self.assertEqual(report["policy_count"], 3)
        self.assertEqual(report["total_matching_resources"], 0)
        self.assertEqual(len(report["policies"]), 3)


if __name__ == "__main__":
    unittest.main()
