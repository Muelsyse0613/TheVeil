"""A companion gauge with a brass spring barrel and a porcelain dial."""
from calendar_case import bed,dial

def build(t):
    bed(t,True)
    dial(t,273.,49.,True)

