"""Carica le osservazioni scaricate (raw/occ/*.json) in una tabella e assegna ogni punto al quartiere (NIL)."""
import os, json, glob
import pandas as pd
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAD = os.path.dirname(R)  # radice del progetto

def carica():
    righe = []
    for fp in sorted(glob.glob(os.path.join(R, 'raw', 'occ', '*.json'))):
        righe += json.load(open(fp, encoding='utf-8'))['rows']
    df = pd.DataFrame(righe).drop_duplicates('key')
    return df

def nil():
    g = json.load(open(os.path.join(RAD, 'docs', 'caldo', 'data', 'nil.geojson'), encoding='utf-8'))
    return [(f['properties']['i'], f['properties']['n'], shape(f['geometry'])) for f in g['features']]

def assegna_nil(df):
    ni = nil()
    geoms = [s for _, _, s in ni]
    tree = STRtree(geoms)
    pts = [Point(x, y) for x, y in zip(df.decimalLongitude, df.decimalLatitude)]
    out = []
    for p in pts:
        c = tree.query(p, predicate='intersects')
        out.append(ni[int(c[0])][0] if len(c) else 0)
    return np.array(out)
