const fs = require('fs');
const path = require('path');

// We are assuming the script runs from the 'web' directory, 
// and the files are currently in ../Science and ../Others
// We will copy them to public/ if they aren't there yet, or just read from public/
const PUBLIC_DIR = path.join(__dirname, '..', 'public');
const DATA_FILE = path.join(PUBLIC_DIR, 'file-index.json');

function scanDirectory(dir, basePath) {
    let results = [];
    const fullPath = path.join(PUBLIC_DIR, basePath);
    
    if (!fs.existsSync(fullPath)) {
        console.warn(`Directory ${fullPath} does not exist. Skipping.`);
        return results;
    }

    const list = fs.readdirSync(fullPath);
    list.forEach(file => {
        const filePath = path.join(fullPath, file);
        const stat = fs.statSync(filePath);
        
        if (stat && stat.isDirectory()) {
            results = results.concat(scanDirectory(filePath, path.posix.join(basePath, file)));
        } else {
            // Only index files, primarily PDFs or similar document formats
            if (file !== '.DS_Store') {
                results.push({
                    name: file,
                    path: '/' + path.posix.join(basePath, file),
                    size: stat.size,
                    type: path.extname(file).replace('.', '').toLowerCase() || 'unknown',
                    folder: basePath
                });
            }
        }
    });
    return results;
}

function generateIndex() {
    let allFiles = [];
    
    if (!fs.existsSync(PUBLIC_DIR)) {
        console.error(`Public directory ${PUBLIC_DIR} does not exist.`);
        return;
    }

    const items = fs.readdirSync(PUBLIC_DIR);
    const directoriesToScan = items.filter(item => {
        const fullPath = path.join(PUBLIC_DIR, item);
        return fs.statSync(fullPath).isDirectory();
    });

    directoriesToScan.forEach(dir => {
        allFiles = allFiles.concat(scanDirectory(dir, dir));
    });

    fs.writeFileSync(DATA_FILE, JSON.stringify(allFiles, null, 2));
    console.log(`Successfully indexed ${allFiles.length} files to ${DATA_FILE}`);
}

generateIndex();
