import os
import zipfile
import shutil

public_dir = os.path.join(os.getcwd(), 'public')

count_extracted = 0
count_deleted = 0

for root, dirs, files in os.walk(public_dir):
    for filename in files:
        if filename.lower().endswith('.zip'):
            zip_path = os.path.join(root, filename)
            print(f"Processing ZIP: {zip_path}")
            
            try:
                with zipfile.ZipFile(zip_path, 'r') as z:
                    for member in z.infolist():
                        # Skip directories inside the zip
                        if member.is_dir():
                            continue
                        
                        # Strip out any inner folders from the ZIP, just get the file name
                        base_name = os.path.basename(member.filename)
                        if not base_name:
                            continue
                            
                        # Place directly in the same folder as the ZIP file
                        # (matching the Science format where PDFs are directly inside the Year folder)
                        target_path = os.path.join(root, base_name)
                        
                        with z.open(member) as source, open(target_path, 'wb') as target:
                            shutil.copyfileobj(source, target)
                            count_extracted += 1
                
                # After successfully extracting all contents, delete the ZIP file
                os.remove(zip_path)
                print(f"Extracted and deleted: {filename}")
                count_deleted += 1
                
            except Exception as e:
                print(f"Failed to process {zip_path}: {e}")

print(f"\nOperation Complete!")
print(f"Extracted {count_extracted} files.")
print(f"Deleted {count_deleted} ZIP files.")
