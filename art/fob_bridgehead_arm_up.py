"""Raised boom. Place 1.95 m left along local X from the closed model origin to hold the post still."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_bridgehead_arm as arm
import fob_bridgehead_build as kit

if __name__ == "__main__":
    kit.build(__file__, 904, arm.paint, lambda m: arm.model(m, up=True), (512, 384))
