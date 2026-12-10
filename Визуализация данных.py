import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import re
import os
import zipfile
import glob

def clean_region(name):
    s = str(name).strip()
    s = re.sub(r’^\d+\s*’, ‘’, s)
    return s.strip()

def clean_product(name):
    s = str(name).strip()
    s = re.sub(r’^w2:p_tovpr:\d+\s*’, ‘’, s)
    s = re.sub(r’^\d+\s+’, ‘’, s)
    return s.strip()

def is_real_region(key):
    c = clean_region(key).lower()
    return (‘федеральный округ’ not in c) and (c != ‘российская федерация’)

def plot_region(region_key, d):
    region_data = d[region_key]
    rows = []
    for cause, prods in region_data.items():
        for prod, corr in prods.items():
            if corr is None or (isinstance(corr, float) and np.isnan(corr)):
                continue
            rows.append({‘Причина’: cause, ‘Продукт’: clean_product(prod), ‘corr’: corr})
    df = pd.DataFrame(rows)
    if df.empty:
        return

    pivot = df.pivot_table(index=‘Причина’, columns=‘Продукт’, values=‘corr’, aggfunc=‘mean’)
    if pivot.empty:
        return

    top_by_abs = pivot.abs().max(axis=1).sort_values(ascending=False).head(15)
    pivot = pivot.loc[top_by_abs.index]

    plt.figure(figsize=(12, 8))
    sns.heatmap(pivot, annot=False, cmap=«coolwarm», center=0, vmin=-1, vmax=1)
    plt.title(f»Корреляционная матрица: {clean_region(region_key)}», fontsize=14)
    plt.xlabel(«Продукты питания»)
    plt.ylabel(«Причины смерти»)
    plt.xticks(rotation=45, ha=‘right’, fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()

    safe = re.sub(r’[^\w\- ]’, ‘_’, clean_region(region_key)).strip()
    fname = f»corr_matrix_{safe}.png»
    plt.savefig(fname, dpi=150, bbox_inches=‘tight’)
    plt.close()
    return fname

saved_files = []
for region in d.keys():
    if is_real_region(region):
        try:
            fname = plot_region(region, d)
            if fname:
                saved_files.append(fname)
        except Exception:
            pass

files = glob.glob(«corr_matrix_*.png»)
with zipfile.ZipFile(«all_matrices.zip», ‘w’) as zipf:
    for f in files:
        zipf.write(f)

with open(«README_generated.md», «w», encoding=«utf-8») as f:
    f.write(«# Корреляционные матрицы регионов\n\n»)
    f.write(«Ниже представлены матрицы для всех регионов.\n\n»)
    for region in d.keys():
        if is_real_region(region):
            safe = re.sub(r’[^\w\- ]’, ‘_’, clean_region(region)).strip()
            fname = f»corr_matrix_{safe}.png»
            if os.path.exists(fname):
                f.write(f»### {clean_region(region)}\n»)
                f.write(f»![{clean_region(region)}]({fname})\n\n»)
