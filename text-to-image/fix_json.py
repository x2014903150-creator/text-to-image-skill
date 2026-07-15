with open(r'D:\trae_file\Prefab_image\text-to-image\assets\style_prompts.json', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace Chinese quotation marks with ASCII quotes
content = content.replace('\u201c', 'QUOTEL').replace('\u201d', 'QUOTER')
# Then escape the quotes properly
content = content.replace('QUOTEL', '"').replace('QUOTER', '"')

with open(r'D:\trae_file\Prefab_image\text-to-image\assets\style_prompts.json', 'w', encoding='utf-8') as f:
    f.write(content)

import json
with open(r'D:\trae_file\Prefab_image\text-to-image\assets\style_prompts.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
print('JSON valid, keys:', list(data.keys()))
