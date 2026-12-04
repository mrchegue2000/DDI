#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Supprime l'ancien bloc DISEASES_DB du fichier app_simple.py"""
import re

with open('app_simple.py', encoding='utf-8') as f:
    content = f.read()

# Supprimer l'ancien bloc de données entre "from diseases_data import DISEASES_DB"
# et "DISEASE_CATEGORIES = sorted"
# Le vieux contenu orphelin commence par "    {\n        \"key\": \"D001\"" 
# et se termine par "]\n\nDISEASE_CATEGORIES"

# Pattern: entre la fin de la ligne import et avant DISEASE_CATEGORIES
pattern = r'(from diseases_data import DISEASES_DB\n)\s*\{.*?\]\n\n(DISEASE_CATEGORIES)'
replacement = r'\1\n\2'

new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

if new_content == content:
    print("Pattern non trouvé, tentative alternative...")
    # Try line-by-line approach
    lines = content.split('\n')
    result = []
    skip = False
    for i, line in enumerate(lines):
        if 'from diseases_data import DISEASES_DB' in line:
            result.append(line)
            skip = True
        elif skip and line.strip() == 'DISEASE_CATEGORIES = sorted(set(d["category"] for d in DISEASES_DB))':
            result.append('')
            result.append(line)
            skip = False
        elif not skip:
            result.append(line)
    new_content = '\n'.join(result)

with open('app_simple.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Done! Lines:", len(new_content.split('\n')))

# Verify syntax
import ast
try:
    ast.parse(new_content)
    print("Syntax OK")
except SyntaxError as e:
    print(f"SyntaxError: {e}")
