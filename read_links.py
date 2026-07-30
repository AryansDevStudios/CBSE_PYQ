with open('links.txt', 'r', encoding='utf-16le') as f:
    for line in f:
        line = line.upper()
        if 'COMPARTMENT' in line:
            continue
        if 'HINDI' in line or 'ENGLISH' in line or 'MATH' in line or 'SOCIAL' in line:
            print(line.strip())
