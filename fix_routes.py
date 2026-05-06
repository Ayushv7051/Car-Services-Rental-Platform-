import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all @app.route('/...') and replace with @app.route('/api/...') where appropriate
# Specifically targeting: /seller, /mechanic, /rental, /user, /admin, /support

pattern = r"@app.route\('/(seller|mechanic|rental|user|admin|support)/"
replacement = r"@app.route('/api/\1/"

new_content = re.sub(pattern, replacement, content)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Routes updated successfully.")
