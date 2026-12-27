"""Time the *demo* cues independently, not the real aircraft."""
import argparse
import json
import time
from pathlib import Path
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path, help="Running --studio --test --browser session directory")
parser.add_argument("--seconds", type=int, default=3050)
args = parser.parse_args()
folder = args.folder.resolve()
base = Path(".research/phase5").resolve()
if folder.parent != base or not folder.name.startswith("session-") or args.seconds <= 0:
    parser.error("Use a current Phase 5 test session and positive duration")
out = base / "observation.json"
begin=time.monotonic()
phases=['Cold','Battery','Starting','Idle','Running','Stopping']
expected=None
t0=0
signals=[]
mirrors=[]
last=None
count=0
while time.monotonic()-begin<args.seconds:
    try:
        power=json.loads((folder/'power.json').read_bytes())
        studio=json.loads((folder/'studio.json').read_bytes())
    except FileNotFoundError: break
    count+=1
    current=power['phase']
    now=time.monotonic()
    if last!=current:
        signals.append(dict(sec=round(now-begin,3),phase=phases[current],fuel=round(power['fuelPct'],2)))
        last=current
    bits=[power[k] for k in ('battery','cautionLamp','starterLamp','runningLamp','fuelLamp')]
    if expected!=bits:
        mirrors.append(dict(sec=round(now-begin,3),expected=''.join(map(str,bits)),ack_ms=None))
        t0=now
        expected=bits
    if studio.get('lamps')==expected and mirrors[-1]['ack_ms'] is None:
        mirrors[-1]['ack_ms']=round(1000*(now-t0),2)
    if count%1200==0:
        print(round(now-begin),phases[current],round(power['fuelPct'],1),len(mirrors),flush=True)
    time.sleep(.05)
if not count:
    parser.error("Waiting for a live power.json and studio.json pair. Retry once the browser is connected.")
summary=dict(scope='Local test only. Local Lua state file to Blender lamp readback. Independent polling every 50 ms nominal. Does not measure screen presentation or aircraft behaviour.',samples=count,elapsed_sec=round(time.monotonic()-begin,2),events=signals,lamps=mirrors)
out.write_text(json.dumps(summary,indent=2)+'\n')
print(len(signals),len(mirrors),flush=True)
