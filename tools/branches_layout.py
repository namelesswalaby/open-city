"""The Branches, study 33. All distances are from a pond's north-south axis."""
# Forest, river middle pair, river end pair. The clear space between
# the stair and the outer row is tightest on the last three floors.
EDGES = ((84,84,84),(81.5,76,76),(78.75,67,76),(76,58.5,76))
PITCH = 5.08
OMIT = {"W2":(0,1),"W4":(0,1),"E1":(3,),"E2":(0,),"E4":(0,1)}


def row(ring,river):
    forest,middle,ends = EDGES[ring]
    if not river:
        middle = ends = forest
    # Inside terrace edge, door of A, door of middle B, door of end B.
    assert ends-19-54 >= 3
    return middle-44, middle-29, middle-19, ends-19
