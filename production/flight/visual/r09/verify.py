"""Retest the same frame sampling with the new inner edge included."""
from pathlib import Path
import hashlib
f=Path(__file__).resolve().parents[1]/'r08/supplement/edge_check.py'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='cf50ac1d9a850463baba4f48b9fa951945e524fb002528982f06bb658ea12466'
script=f.read_text()
script=script.replace("fixed=['Fin',","fixed=['FinInnerEdge','Fin',").replace("if b in ['Fin',","if b in ['FinInnerEdge','Fin',")
exec(compile(script,str(f),'exec'))
