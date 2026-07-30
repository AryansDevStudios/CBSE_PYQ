import os
import shutil
import subprocess

public_dir = os.path.join(os.getcwd(), 'public')
temp_dir_name = 'temp_rar_extract'

count_extracted = 0
count_deleted = 0

for root, dirs, files in os.walk(public_dir):
    # Skip the temporary extraction directory itself
    if temp_dir_name in root:
        continue
        
    for filename in files:
        if filename.lower().endswith('.rar'):
            rar_path = os.path.join(root, filename)
            temp_extract_path = os.path.join(root, temp_dir_name)
            
            print(f"Processing RAR: {rar_path}")
            
            # Create a clean temp directory
            os.makedirs(temp_extract_path, exist_ok=True)
            
            try:
                # Use Windows built-in tar to extract the rar
                result = subprocess.run(['tar', '-xf', rar_path, '-C', temp_extract_path], capture_output=True, text=True)
                
                if result.returncode == 0:
                    # Move all files from the temp directory into the root directory of the rar
                    for temp_root, temp_dirs, temp_files in os.walk(temp_extract_path):
                        for temp_file in temp_files:
                            source_file = os.path.join(temp_root, temp_file)
                            target_file = os.path.join(root, temp_file)
                            
                            # Prevent overwriting
                            if not os.path.exists(target_file):
                                shutil.move(source_file, target_file)
                                count_extracted += 1
                                
                    # Delete the original RAR file
                    os.remove(rar_path)
                    print(f"Extracted and deleted: {filename}")
                    count_deleted += 1
                else:
                    print(f"Failed to extract {rar_path}: {result.stderr}")
                    
            except Exception as e:
                print(f"Error processing {rar_path}: {e}")
                
            finally:
                # Clean up the temp directory
                if os.path.exists(temp_extract_path):
                    shutil.rmtree(temp_extract_path)

print(f"\nRAR Operation Complete!")
print(f"Extracted {count_extracted} files from RARs.")
print(f"Deleted {count_deleted} RAR files.")
