#WARNING!!!!!! This Python script deletes all CSV files that are already presented in the specified folder
from pathlib import Path
folder = path("Enter path in which you want to delete all CSV files")
for file in folder.glob("*.csv"):
    file.unlink()
print("All CSV files deleted!")
