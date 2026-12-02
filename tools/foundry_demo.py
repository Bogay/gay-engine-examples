#!/usr/bin/env python3
"""Write foundry/demos/circuits.jsonl: a recording that builds a small circuit
factory (miner, furnace, belts and an assembler for each ore, into a hub) and
lets it run.

    python3 tools/foundry_demo.py foundry/demos/circuits.jsonl [IDLE_STEP]

Cells are map cells around the start (64, 48); sx/sy turn them into mouse
pixels for the starting camera at zoom 1.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_input  # noqa: E402
steps=["5","1 enter","5"]
dir_=0
def sx(cx): return 16*cx-776
def sy(cy): return 16*cy-625
def tool(k): steps.extend([f"1 {k}","1"])
def setdir(d):
    global dir_
    while dir_!=d: steps.extend(["1 r","1"]); dir_=(dir_+1)%4
def click(cx,cy): steps.extend([f"1 @{sx(cx)},{sy(cy)}","1 mouse-left","1"])
def drag(a,b): steps.extend([f"1 @{sx(a[0])},{sy(a[1])}","1 mouse-left",f"1 mouse-left @{sx(b[0])},{sy(b[1])}","1"])
tool(2); setdir(0); click(57,48)
tool(3); click(60,48)
tool(1); drag((58,48),(59,48)); drag((61,48),(63,48)); setdir(1); click(64,48)
tool(4); click(64,49); steps.extend([f"1 @{sx(64)},{sy(49)}","1 e","1"])
tool(1); click(64,50); tool(5); click(64,51)
setdir(2); tool(2); click(70,49); tool(3); click(66,49); tool(1); drag((69,49),(67,49)); click(65,49)
steps.append(sys.argv[2] if len(sys.argv)>2 else "3600")
make_input.main(sys.argv[1], steps)
