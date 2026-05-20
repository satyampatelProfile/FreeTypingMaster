import json
import re

html_path = r"C:\Users\email\.gemini\antigravity\brain\bca98653-0414-4c01-8aca-751ef0cf9d77\.system_generated\steps\638\content.md"

with open(html_path, "r", encoding="utf-8") as f:
    text = f.read()

match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', text)
if match:
    data = json.loads(match.group(1))
    print("Keys:", list(data.keys()))
    
    # Save the whole dict to a file to examine
    with open("scratch/data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, indent=2)
    print("Saved whole NEXT_DATA to scratch/data.json")
else:
    print("No script tag")
