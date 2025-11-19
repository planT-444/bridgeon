import numpy as np
import matplotlib.pyplot as plt
from constants import *

def in_bounds(x):
    return 0 <= x <= BRIDGE_LENGTH
vec_in_bounds = np.vectorize(in_bounds)

def solve_reactions(load_xs, loads):
    # [1 1; left_reaction_x right_reaction_x]
    reaction_matrix = np.array([[1, 1], [0, BRIDGE_LENGTH]])
    loads_and_moment_loads = np.array([sum(loads), sum(loads * load_xs)])
    return np.linalg.solve(reaction_matrix, loads_and_moment_loads)

n = 10
delta_x = 10

wheel_xs = np.cumsum([52, 176, 164, 176, 164, 176]) - 52
TRAIN_LENGTH = wheel_xs[-1]
wheel_loads = np.array([135/2, 135/2, 135/2, 135/2, 182/2, 182/2])

train_start_cases = np.linspace(-TRAIN_LENGTH, BRIDGE_LENGTH, n)
fig, (sfd, bmd) = plt.subplots(2, 1)
# (-300, -400, 800)
for train_start in train_start_cases:
    load_xs = wheel_xs + train_start
    loads = np.array(wheel_loads)
    print(load_xs)
    print(loads)
    lower_i = 0
    upper_i = len(load_xs)
    for i in range(len(load_xs)):
        if load_xs[i] < 0:
            lower_i = i + 1
        if load_xs[i] > BRIDGE_LENGTH:
            upper_i = i
            break
    load_xs = load_xs[lower_i:upper_i]
    loads = loads[lower_i:upper_i]
    
    print(load_xs)
    print(loads)
    left_reaction, right_reaction = solve_reactions(load_xs, loads)
    
    all_forces = np.concatenate([[left_reaction], -loads, [right_reaction]])
    all_force_xs = np.concatenate([[0], load_xs, [BRIDGE_LENGTH]])
    
    print(all_force_xs)
    print(all_forces)
    
    delta_x = 1
    xs = np.arange(0, BRIDGE_LENGTH + 1, delta_x)
    shear_forces = np.zeros(len(xs))
    cur_shear_force = 0
    cur_force_i = 0
    for i in range(len(xs)):
        x = xs[i]
        while cur_force_i < len(all_forces) and all_force_xs[cur_force_i] == x:
            cur_shear_force += all_forces[cur_force_i]
            cur_force_i += 1
        shear_forces[i] = cur_shear_force
    
    bending_moments = np.zeros(len(xs))
    cur_bending_moment = 0
    for i in range(len(xs)):
        bending_moments[i] = cur_bending_moment
        cur_bending_moment += delta_x * shear_forces[i]
    
    print("AAAAAA")
    print(shear_forces)
    print(bending_moments)

    sfd.plot(xs, shear_forces)
    bmd.plot(xs, bending_moments)
    
plt.show()


    # for force_i in range(len(all_forces)):
    #     force = all_forces[force_i]
    #     force_x = all_force_xs[force_i]
        
    #     if force == 0:
    #         continue
    #     print("force: ", force)
    #     print("force x: ", force_x)
    #     print("last x: ", xs[last_x_i])
    #     print("last x i: ", last_x_i)
    #     cur_x_i = last_x_i + int(np.ceil((force_x - xs[last_x_i])/delta_x))
    #     print("cur x i: ", cur_x_i)
    #     print(shear_forces[:cur_x_i + 1])
    #     shear_forces[last_x_i : cur_x_i + 1] += force
    #     last_x_i = cur_x_i
    # print(shear_forces)
    

    # while cur_x <= BRIDGE_LENGTH:
    #     if 




