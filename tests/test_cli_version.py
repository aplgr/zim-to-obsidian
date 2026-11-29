from importlib.metadata import version
import subprocess
import sys


def test_cli_reports_installed_distribution_version():
    result = subprocess.run(
        [sys.executable, "-m", "zim_to_obsidian", "--version"],
        check=True,
        capture_output=True,
        text=True,
    )

    assert result.stdout.strip().split()[-1] == version("zim-to-obsidian")
