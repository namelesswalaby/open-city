"""The stones that skip (core/toss.gd, mods/base/toys/stones.json): a rough one that sits in a palm,
and a flat piece of shale. Each rests on Z = 0, centred."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()
rough = oc.Part("stone")
rough.lathe((0, 0), [(0.0, 0.028), (0.022, 0.056), (0.05, 0.046), (0.068, 0.018)], 7,
            oc.mat("stone", "#8d877c"), turn=17.0, squash=(1.0, 0.8))
oc.export("toy_stone_rough", [rough], notes="a rough stone for throwing")

oc.reset()
shale = oc.Part("stone")
shale.lathe((0, 0), [(0.0, 0.058), (0.01, 0.075), (0.024, 0.06)], 9,
            oc.mat("shale", "#4f5862"), turn=9.0, squash=(1.0, 0.82))
oc.export("toy_stone_shale", [shale], notes="a flat piece of shale, the good skipping stone")
