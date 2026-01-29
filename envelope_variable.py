import numpy as np
import matplotlib.pyplot as plt
from constants import *
import json

def solve_reactions(load_xs, loads):
    # [1 1; left_reaction_x right_reaction_x]
    reaction_matrix = np.array([[1, 1], [0, BRIDGE_LENGTH]])
    loads_and_moment_loads = np.array([sum(loads), sum(loads * load_xs)])
    return np.linalg.solve(reaction_matrix, loads_and_moment_loads)

def is_close(targetx, candidatex, delta_x):
    return targetx - delta_x/2 <= candidatex < targetx + delta_x/2

def generate_envelopes(n, delta_x, plot=False):
    fig, (sfd, bmd) = plt.subplots(2, 1, constrained_layout=True)

    wheel_xs = np.cumsum([52, 176, 164, 176, 164, 176]) - 52
    TRAIN_LENGTH = wheel_xs[-1]

    # load case 2 - the big ones
    # multiples of P
    light = 1
    heavy = 1.1
    locomotive = 1.38 * heavy
    wheel_loads = np.array([locomotive/2, locomotive/2, light/2, light/2, heavy/2, heavy/2])

    xs = np.arange(0, BRIDGE_LENGTH + 1, delta_x)
    all_shears_forces = np.empty(n, dtype=object)
    all_bending_moments = np.empty(n, dtype=object)

    train_start_cases = np.linspace(-TRAIN_LENGTH, BRIDGE_LENGTH, n)
    case_i = 0
    for train_start in train_start_cases:
        load_xs = wheel_xs + train_start
        loads = np.array(wheel_loads)
        # print(load_xs)
        # print(loads)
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
        
        # print(load_xs)
        # print(loads)
        left_reaction, right_reaction = solve_reactions(load_xs, loads)
        
        all_forces = np.concatenate([[left_reaction], -loads, [right_reaction]])
        all_force_xs = np.concatenate([[0], load_xs, [BRIDGE_LENGTH]])
        
        # print(all_force_xs)
        # print(all_forces)
        
        shear_forces = np.zeros(len(xs))
        cur_shear_force = 0
        cur_force_i = 0
        for i in range(len(xs)):
            x = xs[i]
            while cur_force_i < len(all_forces) and is_close(x, all_force_xs[cur_force_i], delta_x):
                cur_shear_force += all_forces[cur_force_i]
                cur_force_i += 1
            shear_forces[i] = cur_shear_force
        
        bending_moments = np.zeros(len(xs))
        cur_bending_moment = 0
        for i in range(len(xs)):
            bending_moments[i] = cur_bending_moment
            cur_bending_moment += delta_x * shear_forces[i]
        
        # print("AAAAAA")
        # print(shear_forces)
        # print(bending_moments)
        if plot:
            sfd.plot(xs, shear_forces)
            bmd.plot(xs, bending_moments)

        all_shears_forces[case_i] = shear_forces
        all_bending_moments[case_i] = bending_moments
        case_i += 1

    shear_stack = np.abs(np.stack(all_shears_forces, axis = 0)) # type: ignore
    moment_stack = np.stack(all_bending_moments, axis = 0) # type: ignore
    shear_envelope = np.max(shear_stack, axis = 0)
    moment_envelope = np.max(moment_stack, axis = 0)

    if plot:
        sfd.plot(xs, shear_envelope, label = "Shear force envelope", color="black")
        bmd.plot(xs, moment_envelope, label = "Bending moment envelope", color="black")

        fig.suptitle(f"SFD and BMD for {n} loading cases across the bridge")
        sfd.set_title("Shear Force Diagram")
        sfd.legend()
        sfd.set_xlabel("x (mm)")
        sfd.set_ylabel("V (N)")
        bmd.legend()
        bmd.set_xlabel("x (mm)")
        bmd.set_ylabel("M (Nmm)")
        plt.savefig("envelopes_variable")
        plt.show()
    else:
        print([list([float(e) for e in arr]) for arr in (xs, shear_envelope, moment_envelope)])
        with open("envelope variable data.json", "w") as f:
            json.dump([list([float(e) for e in arr]) for arr in (xs, shear_envelope, moment_envelope)], f)

    return xs, shear_envelope, moment_envelope

if __name__ == '__main__':
    # xs, shear_env, moment_env = generate_envelopes(100, DELTA_X, plot=True)
    xs, shear_env, moment_env = generate_envelopes(N, DELTA_X)
    print(np.max(shear_env), np.max(moment_env))
    

