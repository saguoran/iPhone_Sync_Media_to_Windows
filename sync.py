import os
import requests
from tqdm import tqdm

# UPDATE THIS to your PC's IP4 address  > `ipconfig`
PC_IP = "192.168.1.x" 
URL = f"http://{PC_IP}:5000/upload"
EXTS = ('.jpg', '.jpeg', '.png', '.heic', '.mov', '.mp4')

def sync_sequentially():
    # 1. Get the list of all files
    files = [f for f in os.listdir('.') if f.lower().endswith(EXTS)]
    
    if not files:
        print("No files found to sync!")
        return

    print(f"Starting sequential sync of {len(files)} files...")

    # 2. Loop through one by one
    for filename in tqdm(files, desc="Syncing", unit="file"):
        try:
            with open(filename, 'rb') as f:
                # We use a long timeout (300s) for big videos
                response = requests.post(URL, files={'file': f}, timeout=300)
                
                if response.status_code == 200:
                    # 3. Only delete once the PC confirms receipt
                    os.remove(filename)
                else:
                    print(f"\n[!] Server rejected {filename} (Error {response.status_code})")
                    # Break the loop if the server is having a total meltdown
                    break 
        except Exception as e:
            print(f"\n[!] Connection lost on {filename}: {e}")
            print("Check your Wi-Fi or PC Firewall.")
            break

    print("\nBatch Complete!")

if __name__ == "__main__":
    sync_sequentially()