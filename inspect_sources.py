from pathlib import Path

for path in Path('.').rglob('*.py'):
    try:
        data = path.read_bytes()
        for i, b in enumerate(data):
            if b in {0x15, 0x00, 0x1b}:
                print(path, 'bad byte', hex(b), 'at', i)
                break
    except Exception as e:
        print(path, e)
