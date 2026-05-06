with open("app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if "'/api/seller/profile'" in line:
        print("".join(lines[i:i+40]))
        break
