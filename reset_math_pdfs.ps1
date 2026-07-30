$mathDir = "d:\CBSE PYQ\public\Mathematics"
Get-ChildItem -Path $mathDir -Recurse -Filter "*.pdf" | ForEach-Object {
    if ($_.DirectoryName -match "\\(Basic|Standard)$") {
        $parentDir = Split-Path $_.DirectoryName -Parent
        $dest = Join-Path $parentDir $_.Name
        if (-not (Test-Path $dest)) {
            Move-Item -Path $_.FullName -Destination $parentDir -Force
        } else {
            Remove-Item -Path $_.FullName -Force
        }
    }
}
Get-ChildItem -Path $mathDir -Recurse -Directory -Include "Basic", "Standard" | Remove-Item -Force -Recurse
