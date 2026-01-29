
import json
import pprint
import numpy as np
import xsection_utils
from envelope import generate_envelopes
from constants import *
from time import time

max_yield_stress_compress = 6 #MPa
max_yield_stress_tension = 30 #MPa
max_shear_stress_matboard = 4 #MPa
max_shear_stress_glue = 2 #MPa
mu = 0.2 #listed as unitless
E = 4000 #Mpa

#top, bottom, flange left, flange right, left side, right side, left glue tab, right glue tab
# don't use negative areas
section_ranges = [(0, 501), (501, 701),(701, 1201)]
cross_sections = {
    section_ranges[0]: {
        'heights': np.array([
            tmat*2,
            tmat,
            75-tmat,
            75-tmat,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            100,
            80,
            tmat,
            tmat,
            5,
            5
        ]),
        'bottom_ys': np.array([
            75,
            0,
            tmat,
            tmat,
            75-tmat,
            75-tmat
        ])
    },
    section_ranges[1]: {
        'heights': np.array([
            tmat*2,
            tmat,
            75-tmat,
            75-tmat,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            100,
            80,
            tmat*2,
            tmat*2,
            5,
            5
        ]),
        'bottom_ys': np.array([
            75,
            0,
            tmat,
            tmat,
            75-tmat,
            75-tmat
        ])
    },
    section_ranges[2]: {
        'heights': np.array([
            tmat*2,
            tmat,
            75-tmat,
            75-tmat,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            100,
            80,
            tmat,
            tmat,
            5,
            5
        ]),
        'bottom_ys': np.array([
            75,
            0,
            tmat,
            tmat,
            75-tmat,
            75-tmat
        ])
    }


}

y_bars = {}
Is = {}
for section_range, section_dict in cross_sections.items():
    dimensions = xsection_utils.get_dimensions(cross_sections, section_range)
    y_bars[section_range] = xsection_utils.y_bar(*dimensions)
    Is[section_range] = xsection_utils.I(*dimensions)

parts = {
    #(x_start, x_end)
    section_ranges[0]: {
        'centroidal_b': 2 * tmat,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[0]),
            y_bars[section_ranges[0]] # type: ignore
        ),
        'glue_list': [
            (10, 
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[0]),
                75 # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': 500,
        'plate_buckling': { 
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b, y_bottom_from_bottom, height))
            1:[(tmat*2, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*2, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat, 75-y_bars[section_ranges[0]], tmat, 75-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat, 75, tmat, 75-tmat)],
        },
    },
    section_ranges[1]: {
        'centroidal_b': 2 * tmat,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
            y_bars[section_ranges[1]] # type: ignore
        ),
        'glue_list': [
            (10,
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
                75 # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': 200,
        'plate_buckling': {
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b, y_bottom_from_bottom, height)
            1:[(tmat*2, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*2, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat*2, 75-y_bars[section_ranges[1]], tmat, 75-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat*2, 75, tmat, 75-tmat)], #sides
        },
    },
    section_ranges[2]: {
        'centroidal_b': 2 * tmat,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[2]),
            y_bars[section_ranges[2]] # type: ignore
        ),
        'glue_list': [
            (10,
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[2]),
                75 # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': 500,
        'plate_buckling': {
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b)
            1:[(tmat*2, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*2, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat, 75-y_bars[section_ranges[2]], tmat, 75-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat, 75, tmat, 75-tmat)],
        },
    }
}


with open("envelope data.json", "r") as f:
    xs, shear_env, moment_env, = [np.array(arr) for arr in json.load(f)]
    
for section_range, section_dict in parts.items():
    x_start, x_end = section_range
    plate_buckling_dict = section_dict['plate_buckling']
    
    # partition bounds
    x_start_i = x_start // DELTA_X
    x_end_i = x_end // DELTA_X
    moment_max = np.max(moment_env[x_start_i: x_end_i])
    shear_max = np.max(shear_env[x_start_i: x_end_i])
    loc_moment_max = xs[x_start_i + np.argmax(moment_env[x_start_i: x_end_i])]
    loc_shear_max = xs[x_start_i + np.argmax(shear_env[x_start_i: x_end_i])]

    print("--------------------------------------------------")
    print(f"FOS data for x = {x_start} to x = {x_end}")
    print(f"Max moment is {moment_max} at x = {loc_moment_max}")
    print(f"Max shear is {shear_max} at x = {loc_shear_max}")

    total_height = xsection_utils.total_height(
            *xsection_utils.get_dimensions(cross_sections, section_range)
    )
    y_bar = y_bars[section_range]
    I = Is[section_range]
    y_compress_max = total_height - y_bar
    y_tension_max = y_bar

    # cross-sectional properties
    print("Cross section height:", total_height)
    print("I: ", I)
    print("y_bar: ", y_bar)

    #check FOS for flexural stress (compression)
    flex_compression_stress = moment_max*y_compress_max/I
    FOS_whole_flex_stress_compression = (max_yield_stress_compress) / flex_compression_stress
    print(f"Maximum flexural compression stress: {flex_compression_stress}")
    print(f"FOS flexural compression stress: {FOS_whole_flex_stress_compression}")
    print()

    # check FOS for flexural stress (tension)
    flex_tension_stress = (moment_max*y_tension_max/I)
    FOS_whole_flex_stress_tension = (max_yield_stress_tension) / flex_tension_stress
    print(f"Maximum flexural tension stress: {flex_tension_stress}")
    print(f"FOS flexural tension stress: {FOS_whole_flex_stress_tension}")
    print()

    # check glue with shear
    for glue_tab in section_dict['glue_list']:
        b, Q = glue_tab
        print(f"b is {b}, Q is {Q}")
        shear_stress = shear_max*Q/(I*b)
        FOS_glue = max_shear_stress_glue/shear_stress
        print(f"Maximum glue shear stress: {shear_stress}")
        print(f"FOS glue shear stress: {FOS_glue}")
        print()

    #check centroidal axis with shear
    Q = section_dict['centroidal_Q']
    b = section_dict['centroidal_b']
    CA_shear = shear_max*Q/(I*b)
    FOS_CA_shear = max_shear_stress_matboard/(CA_shear)
    print(f"b is {b}, Q is {Q}")
    print(f"Maximum matboard shear stress: {CA_shear}")
    print(f"FOS matboard shear stress: {FOS_CA_shear}")
    print()

    #iterate over all failure types for this section of interest defined from x_start, x_end
    for buckling_mode, sub_piece_list in plate_buckling_dict.items(): 
        #iterate over all subpieces for this section of interest defined from x_start, x_end
        for sub_piece in sub_piece_list: 
            t, b = sub_piece[0], sub_piece[1]
            y_bottom_from_bottom = sub_piece[2]
            height = sub_piece[3]

            print("BUCKLING MODE", buckling_mode)
            print(sub_piece)

            if buckling_mode == 4: # shear buckling
                k=5
                a = section_dict['diaphragm_dist']
                yield_crit = k * np.pi ** 2 * E / (12 * (1 - mu ** 2)) * ((t / b) ** 2 + (t / a) ** 2)
                FOS_thin_plate_shear = yield_crit/CA_shear
                print("Critical shear stress:", yield_crit)
                print("FOS case 4 plate buckling:", FOS_thin_plate_shear)
                continue

            #else, check for thin-plate buckling (non-shear)
            elif buckling_mode == 1: # Restrained on 2 sides, constant stress
                k=4
                yield_crit = k*np.pi**2*E/(12*(1-mu**2))*(t/b)**2
            elif buckling_mode == 2: # Restrained on 1 side, constant stress
                k=0.425
                yield_crit = k*np.pi**2*E/(12*(1-mu**2))*(t/b)**2
            elif buckling_mode == 3: # Restrained on 2 sides, linear varying stress
                k=6
                yield_crit = k * np.pi ** 2 * E / (12 * (1 - mu ** 2)) * (t / b) ** 2

            y_bottom_from_bottom = sub_piece[2]
            height = sub_piece[3]
            
            FOS_thin_plate = (yield_crit)/abs(moment_max*(y_bottom_from_bottom+height-y_bar)/I)
            
            print("Critical shear stress:", yield_crit)
            print(f"FOS case {buckling_mode} plate buckling:", FOS_thin_plate)
            print()
    
    print('\n' * 2)



print("--------------------------------------------------")
# trying to see if we could make y_bar / (y_top - y_bar)
# closer to 30 MPa / 6 MPa (optimizing y_bar for tension/compression)
for section_range in section_ranges:
    print(section_range)
    print("I: ", Is[section_range])
    print("y bar: ", y_bars[section_range])
    section_height = xsection_utils.total_height(*xsection_utils.get_dimensions(cross_sections, section_range))
    print("centroid to top: ", section_height - y_bars[section_range])
    print("y bar / c to top ", y_bars[section_range] / (section_height - y_bars[section_range]))
    print()

print('\n' * 2)
print("--------------------------------------------------")
# once we added variables, this was a quick way to check the dimensions
pprint.pp(cross_sections)