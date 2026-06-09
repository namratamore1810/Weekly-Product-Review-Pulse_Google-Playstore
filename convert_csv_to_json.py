import os
import pandas as pd
import glob

def convert_csvs_to_json():
    data_dir = "data"
    csv_files = glob.glob(os.path.join(data_dir, "*.csv"))
    
    for csv_file in csv_files:
        try:
            # Read CSV
            df = pd.read_csv(csv_file)
            # Create JSON filename
            json_file = csv_file.replace(".csv", ".json")
            # Save as JSON (records format)
            df.to_json(json_file, orient="records", indent=4)
            print(f"Converted {csv_file} to {json_file}")
            # Optionally remove the old CSV to clean up
            os.remove(csv_file)
        except Exception as e:
            print(f"Failed to convert {csv_file}: {e}")

if __name__ == "__main__":
    convert_csvs_to_json()
