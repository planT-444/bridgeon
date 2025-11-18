import numpy as np
from constants import *

def in_bounds(x):
    return 0 <= x <= BRIDGE_LENGTH

vec_in_bounds = np.vectorize(in_bounds)

def solve_reactions(load_xs, loads):
    # [1 1; left_reaction_x right_reaction_x]
    reaction_matrix = np.array([[1, 1], [0, BRIDGE_LENGTH]])
    loads_and_moment_loads = np.array([loads, load_xs])
    return np.linalg.solve(reaction_matrix, loads_and_moment_loads)

n = 10
delta_x = 10

wheel_xs = np.cumsum([52, 176, 164, 176, 164, 176]) - 52
TRAIN_LENGTH = wheel_xs[-1]
wheel_loads = np.array([135/2, 135/2, 135/2, 135/2, 182/2, 182/2])

for train_start in np.linspace(-300, BRIDGE_LENGTH, 1):
    load_xs = wheel_xs + train_start
    loads = wheel_loads * vec_in_bounds(load_xs)
    print(train_start)
    print(load_xs)
    print(loads)
    left_reaction, right_reaction = solve_reactions(load_xs, loads)
    print(left_reaction, right_reaction)


