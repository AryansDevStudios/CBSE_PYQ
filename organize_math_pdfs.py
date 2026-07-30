import os
import shutil

public_math_dir = os.path.join(os.getcwd(), 'public', 'Mathematics')

def categorize_math_pdf(filename):
    lower_name = filename.lower()
    
    # Check explicitly for Basic
    if 'basic' in lower_name or '430' in lower_name or '241' in lower_name:
        return 'Basic'
    
    # Check explicitly for Standard
    if 'standard' in lower_name or 'std' in lower_name or '041' in lower_name:
        return 'Standard'
        
    # If it lacks explicit markers, it is from the years before the 
    # Basic/Standard split, so it defaults to Standard.
    return 'Standard'

moved_count = 0

for root, dirs, files in os.walk(public_math_dir):
    # We only want to process the year directories (e.g., Mathematics_2026, Mathematics_2025_ms)
    # We don't want to process the newly created Basic/Standard directories themselves
    basename = os.path.basename(root)
    if basename in ['Basic', 'Standard']:
        continue
        
    for filename in files:
        if filename.lower().endswith('.pdf'):
            category = categorize_math_pdf(filename)
            
            source_path = os.path.join(root, filename)
            target_dir = os.path.join(root, category)
            target_path = os.path.join(target_dir, filename)
            
            # Ensure the Basic/Standard target directory exists
            os.makedirs(target_dir, exist_ok=True)
            
            # Move the file
            if not os.path.exists(target_path):
                shutil.move(source_path, target_path)
                moved_count += 1
                print(f"Moved [{category}]: {filename}")

print(f"\nOperation Complete! Moved {moved_count} Mathematics PDFs into Basic/Standard folders.")
