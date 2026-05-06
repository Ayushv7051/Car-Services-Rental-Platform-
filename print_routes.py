with open("app.py", "r", encoding="utf-8") as f:
    for line in f:
        if "@app.route" in line:
            print(line.strip())
