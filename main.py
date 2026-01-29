import json
import numpy as np
import xsection_utils
from constants import *
import pprint

def range_length(section_range):
    a, b = section_range
    return b - a

max_yield_stress_compress = 6 #MPa
max_yield_stress_tension = 30 #MPa
max_shear_stress_matboard = 4 #MPa
max_shear_stress_glue = 2 #MPa
mu = 0.2 #listed as unitless
E = 4000 #Mpa

# cross section variables
top_flange_width = 120
top_flange_thickness_sides = 2
top_flange_thickness_middle = 3
extra_web_height_sides = tmat * (top_flange_thickness_middle - top_flange_thickness_sides)
web_thickness_sides = 1
web_height = 95
web_gap = 80
glue_tab_size = 5
diaphragm_area = web_gap * web_height * 2
num_diaphragms_sides = 3
num_diaphragms_middle = 4
section_ranges = [(0, 250), (250, 950),(950, 1201)]

# data structure to store dimensions of a pi beam cross section
cross_sections = {
    section_ranges[0]: {
        'heights': np.array([
            tmat*top_flange_thickness_sides,
            web_height + extra_web_height_sides,
            web_height + extra_web_height_sides,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            top_flange_width,
            tmat*web_thickness_sides,
            tmat*web_thickness_sides,
            glue_tab_size*web_thickness_sides,
            glue_tab_size*web_thickness_sides
        ]),
        'bottom_ys': np.array([
            web_height + extra_web_height_sides,
            0,
            0,
            web_height-tmat,
            web_height-tmat
        ])
    },
    section_ranges[1]: {
        'heights': np.array([
            tmat*top_flange_thickness_middle,
            web_height,
            web_height,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            top_flange_width,
            tmat,
            tmat,
            glue_tab_size,
            glue_tab_size
        ]),
        'bottom_ys': np.array([
            web_height,
            0,
            0,
            web_height-tmat,
            web_height-tmat
        ])
    },
    section_ranges[2]: {
        'heights': np.array([
            tmat*top_flange_thickness_sides,
            web_height + extra_web_height_sides,
            web_height + extra_web_height_sides,
            tmat,
            tmat,
        ]),
        'widths': np.array([
            top_flange_width,
            tmat*web_thickness_sides,
            tmat*web_thickness_sides,
            glue_tab_size*web_thickness_sides,
            glue_tab_size*web_thickness_sides
        ]),
        'bottom_ys': np.array([
            web_height + extra_web_height_sides,
            0,
            0,
            web_height-tmat,
            web_height-tmat
        ])
    }


}

# generating cross-sectional properties
y_bars = {}
Is = {}
for section_range, section_dict in cross_sections.items():
    dimensions = xsection_utils.get_dimensions(cross_sections, section_range)
    y_bars[section_range] = xsection_utils.y_bar(*dimensions)
    Is[section_range] = xsection_utils.I(*dimensions)

# data used to check FOS against various types of failure
# references cross sectional properties just calculated

parts = {
    # (x_start, x_end)
    section_ranges[0]: {
        'centroidal_b': 2 * tmat * web_thickness_sides,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[0]),
            y_bars[section_ranges[0]] # type: ignore
        ),
        'glue_list': [ #length of glue strip, Q for that glue
            (
                10,
                xsection_utils.Q(
                    *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
                    web_height # type: ignore
                )
            ) 
        ],
        'diaphragm_dist': range_length(section_ranges[0])/num_diaphragms_sides,
        'plate_buckling': { 
            # Failure type: (thickness, b, y_bottom_from_bottom, height)
            1:[(tmat*top_flange_thickness_sides, web_gap, web_height, tmat)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_sides, (top_flange_width - web_gap)/2, web_height, tmat)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat*web_thickness_sides, web_height-y_bars[section_ranges[0]], tmat, web_height-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat*web_thickness_sides, web_height, tmat, web_height-tmat)],
        },
    },
    section_ranges[1]: {
        'centroidal_b': 2 * tmat,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
            y_bars[section_ranges[1]] # type: ignore
        ),
        'glue_list': [ #length of glue strip, Q for that glue
            (
                10,
                xsection_utils.Q(
                    *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
                    web_height # type: ignore
                )
            ) 
        ],
        'diaphragm_dist': range_length(section_ranges[1])/num_diaphragms_middle,
        'plate_buckling': {
            # Failure type: (thickness, b, y_bottom_from_bottom, height)
            1:[(tmat*top_flange_thickness_middle, web_gap, web_height, tmat)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_middle, (top_flange_width - web_gap)/2, web_height, tmat)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat, web_height-y_bars[section_ranges[1]], tmat, web_height-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat, web_height, tmat, web_height-tmat)], #sides
        },
    },
    section_ranges[2]: {
        'centroidal_b': 2 * tmat * web_thickness_sides,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[2]),
            y_bars[section_ranges[2]] # type: ignore
        ),
        'glue_list': [ #length of glue strip, Q for that glue
            (
                10,
                xsection_utils.Q(
                    *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
                    web_height # type: ignore
                )
            ) 
        ],
        'diaphragm_dist': range_length(section_ranges[2])/num_diaphragms_sides,
        'plate_buckling': {
            # Failure type: (thickness, b, y_bottom_from_bottom, height)
            1:[(tmat*top_flange_thickness_sides, web_gap, web_height, tmat)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_sides, (top_flange_width - web_gap)/2, web_height, tmat)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat*web_thickness_sides, web_height-y_bars[section_ranges[2]], tmat, web_height-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat*web_thickness_sides, web_height, tmat, web_height-tmat)],
        },
    }
}

# read generated envelope data from envelope.py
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
# matboard area estimate
num_diaphragms = num_diaphragms_middle + 2 * num_diaphragms_sides + 1
print(f"Num diaphragms: {num_diaphragms}")
print(f"Diaphragm area: {diaphragm_area}")

total_area = 0
for section_range in section_ranges:
    boards = xsection_utils.mat_used(*xsection_utils.get_dimensions(cross_sections, section_range), section_range)
    print(f"Matboard boards for {section_range}: {boards}")
    total_area += sum([width * length * thickness for width, length, thickness in boards])
total_area += diaphragm_area * num_diaphragms
print(f"Total area of matboard: ", total_area)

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

#