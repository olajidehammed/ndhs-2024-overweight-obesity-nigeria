# Run from a Google Colab PYTHON cell after uploading the ZIP and NGIR8BFL.sav to MyDrive.
from pathlib import Path
import os, shutil, subprocess, zipfile

zip_path = "/content/drive/MyDrive/NDHS_Analysis_Code_Updated_2026-10-22.zip"
data_path = "/content/drive/MyDrive/NGIR8BFL.sav"

if not Path(zip_path).is_file():
    raise FileNotFoundError(f"Code ZIP not found: {zip_path}. Upload the downloaded ZIP to MyDrive first.")
if not Path(data_path).is_file():
    raise FileNotFoundError(f"DHS data not found: {data_path}. Confirm Google Drive is mounted and the file is in MyDrive.")
rscript = shutil.which("Rscript")
if rscript is None:
    raise EnvironmentError("Rscript executable is unavailable in this Colab runtime. Check your R installation first.")

extract_root = Path("/content/ndhs_code")
extract_root.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(zip_path) as zf:
    zf.extractall(extract_root)
project_dir = extract_root / "NDHS2024_BMI_multinomial"
env = os.environ.copy()
env["NDHS_DATA_PATH"] = data_path

result = subprocess.run(
    [rscript, "--vanilla", "replication/replication_R.R"],
    cwd=str(project_dir), env=env, text=True, capture_output=True
)
print("=== R STDOUT ===")
print(result.stdout[-30000:])
print("=== R STDERR ===")
print(result.stderr[-15000:])
print("R exit code:", result.returncode)
print("R log:", project_dir / "replication_output" / "R_run_log.txt")
print("Comparison outputs:", project_dir / "replication_output")
if result.returncode != 0:
    raise RuntimeError("R replication failed. Review the stderr and R_run_log.txt above.")
