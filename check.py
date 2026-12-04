from diseases_data import DISEASES_DB
print(f"Nombre de maladies: {len(DISEASES_DB)}")
cats = set(d['category'] for d in DISEASES_DB)
print(f"Categories: {sorted(cats)}")
