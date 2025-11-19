import numpy as np
import cross_sectional_properties as xsection
from envelope import generate_envelopes
from constants import *

max_yield_stress_compress = 6 #MPa
max_yield_stress_tension = 30 #MPa
max_shear_stress_matboard = 4 #MPa
max_shear_stress_glue = 2 #MPa
mu = 0.2 #listed as unitless
E = 4000 #Mpa

return_dict = {}

#top, bottom, flange left, flange right, left side, right side, left glue tab, right glue tab
cross_sections = {
    (0,1201): {
        'total_height': 75+tmat,
        'heights': np.array([
            tmat,
            tmat,
            tmat,
            tmat,
            75-tmat,
            75-tmat,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            80,
            80,
            10,
            10,
            tmat,
            tmat,
            5,
            5
        ]),
        'bottom_ys': np.array([
            75,
            0,
            75,
            75,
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
    dimensions = (section_dict[k] for k in ('widths', 'heights', 'bottom_ys'))
    y_bars[section_range] = xsection.y_bar(*dimensions)
    Is[section_range] = xsection.I(*dimensions)

parts = {
    #(x_start, x_end)
    (0, 1201): {
        'centroidal_Q': ,
        'centroidal_b': ,
        'glue_list': [
            (10, 200) #length of glue strip, Q for that glue
        ],
        'plate_buckling': { 
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (height, width, y_bottom_from_bottom, thickness, b, stress_mode)
            1:[(tmat, 80, 75-0.5*tmat, tmat, 80, "compress"),(tmat, 80, 0.5*tmat, tmat, 80, "tension")], #two sides restrained, constant #Top (no flange), bottom
            2:[(tmat, 10, 75-0.5*tmat, tmat, "compress")], #one side restrained, constant stress #Flanges
            3:[(75, tmat, 0.5*75, tmat, 75-y_bars[(0,1201)], "compress")], #two sides restrained, linear varying stress #sides
            4:[(75, tmat, 0.5*75, tmat, 75, "N/A")],
            5:[] #don't care about buckling, glue tabs basically
        },
    }
}


xs, moment_env, shear_env = generate_envelopes(N, DELTA_X)

for section_range, section_dict in parts.items():
    x_start, x_end = section_range
    plate_buckling_dict = section_dict['plate_buckling']
    
    #Create another vector within the partition
    #get the maximum moment from moment envelope in this partition
    x_start_i = x_start // DELTA_X
    x_end_i = x_end // DELTA_X
    moment_max = np.max(moment_env[x_start_i: x_end_i])
    #get the maximum shear from shear envelope in this partition
    shear_max = np.max(shear_env[x_start_i: x_end_i])

    #check FOS for flexural stress (compression)
    y_bar = y_bars[section_range]
    I = Is[section_range]
    y_compress_max = cross_sections[section_range]['total_height'] - y_bar
    y_tension_max = y_bar
    FOS_whole_flex_stress_compression = (max_yield_stress_compress) / (moment_max*y_compress_max/I)
    return_dict[f"FOS_whole_flex_stress_compression (xstart is {x_start})"] = FOS_whole_flex_stress_compression

    #check FOS for flexural stress (tension)
    FOS_whole_flex_stress_tension = (max_yield_stress_tension)/ (moment_max*y_tension_max/I)
    return_dict[f"FOS_whole_flex_stress_tension (xstart is {x_start})"] = FOS_whole_flex_stress_tension

    #check glue with shear
    for glue_tab in section_dict['glue_list']:
        b, Q = glue_tab

        FOS_glue = max_shear_stress_glue/(shear_max*Q/(I*b))
        return_dict[f"FOS_glue (glue_tab is {glue_tab}): "] = FOS_glue

    #check centroidal axis with shear
    Q = section_dict['centroidal_Q']
    b = section_dict['centroidal_b']
    FOS_CA_shear = shear_max*Q/(I*b)
    return_dict[f"FOS_CA_shear: "] = FOS_CA_shear

    #iterate over all failure types for this section of interest defined from x_start, x_end
    for buckling_mode, sub_piece_list in plate_buckling_dict.items(): 
        #iterate over all subpieces for this section of interest defined from x_start, x_end
        for sub_piece in sub_piece_list: 
            t = sub_piece[3]
            b = sub_piece[4]
            stress_mode = sub_piece[5]
            if buckling_mode == 0:
                #don't care about buckling
                continue
            # else, check for thin-plate shear buckling in subpiece
            if buckling_mode == 4: # shear buckling
                k=5
                a = int(input("please enter a value for a (start x is {start_x}, end x is {end_x}): "))
                yield_crit = k * np.pi ** 2 * E / (12 * (1 - mu ** 2)) * ((t / b) ** 2 + (t / a) ** 2)
                FOS_thin_plate_shear = max_shear_stress_matboard/(yield_crit)
                return_dict[f"FOS_thin_plate_shear (piece is {sub_piece}): "] = FOS_thin_plate_shear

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

            if stress_mode == "compress":
                FOS_thin_plate = max_yield_stress_compress/(yield_crit)
            elif stress_mode == "tension":
                FOS_thin_plate = max_yield_stress_tension/(yield_crit)
            else:
                print(f"ERROR: {stress_mode} not recognized as a valid stress mode")
            return_dict[f"FOS_thin_plate (piece is {sub_piece}): "] = FOS_thin_plate

for tuple in return_dict.items():
    print(tuple[0], tuple[1])