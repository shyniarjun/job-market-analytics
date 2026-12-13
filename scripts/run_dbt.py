import os
import sys

from dbt.cli.main import cli

os.chdir("transform")
sys.argv = ["dbt", *sys.argv[1:], "--profiles-dir", "."]
cli()