"""Compare exported distance totals. Runs entirely on your computer."""
import argparse,csv
from decimal import Decimal
from pathlib import Path

def read(filename,unit):
    with Path(filename).open(encoding="utf-8-sig",newline="") as f:
        rows=csv.reader(f)
        header=[h.strip().lower() for h in next(rows)]
        distances=[i for i,h in enumerate(header) if h=="distance"]
        dual=len(distances)==2 and "activity date" in header and "activity id" in header
        if not dual and len(distances)!=1:
            raise ValueError("Expected a Distance column or the two Strava Distance fields")
        total=Decimal(0)
        count=0
        for row in rows:
            if not row: continue
            if len(row)!=len(header): raise ValueError(f"Width mismatch near line {rows.line_num}")
            raw=row[distances[-1]].strip()
            if not raw or "," in raw: raise ValueError(f"Check distance near line {rows.line_num}")
            distance=Decimal(raw)
            if not distance.is_finite() or distance<0: raise ValueError(f"Invalid distance near line {rows.line_num}")
            total+=distance*({"km":1000,"mi":Decimal("1609.344"),"m":1}["m" if dual else unit])
            count+=1
        return count,total/1000

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ["a","b"]:
        p.add_argument(k)
        p.add_argument("--"+k+"-unit",choices=["km","mi","m"],default="km")
    args=p.parse_args()
    a=read(args.a,args.a_unit)
    b=read(args.b,args.b_unit)
    print(f"A: {a[0]} rows, {a[1]:.3f} km\nB: {b[0]} rows, {b[1]:.3f} km\nA - B: {a[1]-b[1]:+.3f} km")
