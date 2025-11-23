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

return_dict = {}

#top, bottom, flange left, flange right, left side, right side, left glue tab, right glue tab
# don't use negative areas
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

y_bars = {}
Is = {}
for section_range, section_dict in cross_sections.items():
    dimensions = xsection_utils.get_dimensions(cross_sections, section_range)
    y_bars[section_range] = xsection_utils.y_bar(*dimensions)
    Is[section_range] = xsection_utils.I(*dimensions)

parts = {
    #(x_start, x_end)
    section_ranges[0]: {
        'centroidal_b': 2 * tmat * web_thickness_sides,
        'centroidal_Q': xsection_utils.Q(
            *xsection_utils.get_dimensions(cross_sections, section_ranges[0]),
            y_bars[section_ranges[0]] # type: ignore
        ),
        'glue_list': [
            (10, 
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[0]),
                web_height # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': range_length(section_ranges[0])/num_diaphragms_sides,
        'plate_buckling': { 
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b, y_bottom_from_bottom, height))
            1:[(tmat*top_flange_thickness_sides, web_gap, web_height, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_sides, (top_flange_width - web_gap)/2, web_height, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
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
        'glue_list': [
            (10,
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[1]),
                web_height # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': range_length(section_ranges[1])/num_diaphragms_middle,
        'plate_buckling': {
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b, y_bottom_from_bottom, height)
            1:[(tmat*top_flange_thickness_middle, web_gap, web_height, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_middle, (top_flange_width - web_gap)/2, web_height, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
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
        'glue_list': [
            (10,
            xsection_utils.Q(
                *xsection_utils.get_dimensions(cross_sections, section_ranges[2]),
                web_height # type: ignore
            )
            ) #length of glue strip, Q for that glue
        ],
        'diaphragm_dist': range_length(section_ranges[2])/num_diaphragms_sides,
        'plate_buckling': {
            #Key: Failure type
            #Value: #list of sub-pieces of tuple form
            # (thickness, b)
            1:[(tmat*top_flange_thickness_sides, web_gap, web_height, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat*top_flange_thickness_sides, (top_flange_width - web_gap)/2, web_height, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat*web_thickness_sides, web_height-y_bars[section_ranges[2]], tmat, web_height-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat*web_thickness_sides, web_height, tmat, web_height-tmat)],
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
    print(f"location of max moment is {loc_moment_max}, location of max shear is {loc_shear_max}")

    print(f"max moment is {moment_max}, max shear is {shear_max}")

    #check FOS for flexural stress (compression)
    y_bar = y_bars[section_range]
    I = Is[section_range]
    y_compress_max = (
        xsection_utils.total_height(
            *xsection_utils.get_dimensions(cross_sections, section_range)
        ) - y_bar
    )
    y_tension_max = y_bar
    FOS_whole_flex_stress_compression = (max_yield_stress_compress) / (moment_max*y_compress_max/I)
    return_dict[f"section [{x_start} to {x_end}] FOS_whole_flex_stress_compression (xstart is {x_start})"] = FOS_whole_flex_stress_compression

    #check FOS for flexural stress (tension)
    FOS_whole_flex_stress_tension = (max_yield_stress_tension)/ (moment_max*y_tension_max/I)
    return_dict[f"section [{x_start} to {x_end}] FOS_whole_flex_stress_tension (xstart is {x_start})"] = FOS_whole_flex_stress_tension

    #check glue with shear
    for glue_tab in section_dict['glue_list']:
        b, Q = glue_tab
        print(f"b is {b}, Q is {Q}")
        FOS_glue = max_shear_stress_glue/(shear_max*Q/(I*b))
        return_dict[f"section [{x_start} to {x_end}] FOS_glue (glue_tab is {glue_tab}): "] = FOS_glue

    #check centroidal axis with shear
    Q = section_dict['centroidal_Q']
    b = section_dict['centroidal_b']
    CA_shear = shear_max*Q/(I*b)
    FOS_CA_shear = max_shear_stress_matboard/(CA_shear)
    return_dict[f"section [{x_start} to {x_end}] FOS_CA_shear: "] = FOS_CA_shear

    #iterate over all failure types for this section of interest defined from x_start, x_end
    for buckling_mode, sub_piece_list in plate_buckling_dict.items(): 
        #iterate over all subpieces for this section of interest defined from x_start, x_end
        for sub_piece in sub_piece_list: 
            t, b = sub_piece[0], sub_piece[1]
            y_bottom_from_bottom = sub_piece[2]
            height = sub_piece[3]

            return_dict_key = f"section [{x_start} to {x_end}] FOS_thin_plate (buckling mode {buckling_mode}, piece is {sub_piece}): "

            if buckling_mode == 4: # shear buckling

                k=5
                a = section_dict['diaphragm_dist']
                yield_crit = k * np.pi ** 2 * E / (12 * (1 - mu ** 2)) * ((t / b) ** 2 + (t / a) ** 2)
                FOS_thin_plate_shear = yield_crit/CA_shear
                return_dict[return_dict_key] = FOS_thin_plate_shear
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

            print("BUCKLING MODE", buckling_mode) #hello world
            print(sub_piece)
            y_bottom_from_bottom = sub_piece[2]
            height = sub_piece[3]

            if buckling_mode == 3 and t == 2.54:
                print(f"flexural case 3 stress: ", abs(moment_max*(y_bottom_from_bottom+height-y_bar)/I))
                print(f"yield crit: ", yield_crit)
                print(E, mu, t, b, y_bar, I)


            FOS_thin_plate = (yield_crit)/abs(moment_max*(y_bottom_from_bottom+height-y_bar)/I)
            
            return_dict[return_dict_key] = FOS_thin_plate


for tup in return_dict.items():
    print(tup[0], tup[1])

print()
total_area = 0
for section_range in section_ranges:
    boards = xsection_utils.mat_used(*xsection_utils.get_dimensions(cross_sections, section_range), section_range)
    print(f"Matboard boards for {section_range}: {boards}")
    total_area += sum([width * length * thickness for width, length, thickness in boards])

num_diaphragms = num_diaphragms_middle + 2 * num_diaphragms_sides + 1
print(f"Num diaphragms: {num_diaphragms}")
print(f"Diaphragm area: {diaphragm_area}")
total_area += diaphragm_area * num_diaphragms
print(f"Total area of matboard: ", total_area)
print('\n' * 8)
for section_range in section_ranges:
    print("I: ", Is[section_range])
    print("y bar: ", y_bars[section_range])
    section_height = xsection_utils.total_height(*xsection_utils.get_dimensions(cross_sections, section_range))
    print("centroid to top: ", section_height - y_bars[section_range])
    print("y bar / c to top ", y_bars[section_range] / (section_height - y_bars[section_range]))

pprint.pp(cross_sections)
print(extra_web_height_sides)