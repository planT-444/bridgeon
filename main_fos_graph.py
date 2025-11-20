import numpy as np
import xsection_utils
from envelope import generate_envelopes
from constants import *
from time import time
import matplotlib.pyplot as plt

max_yield_stress_compress = 6 #MPa
max_yield_stress_tension = 30 #MPa
max_shear_stress_matboard = 4 #MPa
max_shear_stress_glue = 2 #MPa
mu = 0.2 #listed as unitless
E = 4000 #Mpa

return_dict = {}

#top, bottom, flange left, flange right, left side, right side, left glue tab, right glue tab
# don't use negative areas
section_ranges = [(0, 501), (501, 701),(701, 1201)]
cross_sections = {
    section_ranges[0]: {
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
    },
    section_ranges[1]: {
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
            tmat*2,
            tmat*2,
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
    },
    section_ranges[2]: {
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
            1:[(tmat, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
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
            1:[(tmat, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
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
            1:[(tmat, 80-tmat, 75, 1.27)], #two sides restrained, constant #Flanges (between webs)
            2:[(tmat, 10+tmat/2, 75, 1.27)], #one side restrained, constant stress #Flanges (outside webs)
            3:[(tmat, 75-y_bars[section_ranges[2]], tmat, 75-tmat)], #two sides restrained, linear varying stress #sides
            4:[(tmat, 75, tmat, 75-tmat)],
        },
    }
}


print(time())
# xs, moment_env, shear_env = generate_envelopes(1, DELTA_X)
xs, shear_env, moment_env, = generate_envelopes(N, DELTA_X)
print(time())

fig, fos = plt.subplots()
fos_comprs = np.zeros(len(xs))
fos_tenss = np.zeros(len(xs))
fos_shear_glues = np.zeros(len(xs))
fos_shear_mats = np.zeros(len(xs))
fos_case1 = np.zeros(len(xs))
fos_case2 = np.zeros(len(xs))
fos_case3 = np.zeros(len(xs))
fos_case4 = np.zeros(len(xs))

for section_range, section_dict in parts.items():
    y_bar = y_bars[section_range]
    I = Is[section_range]
    y_compress_max = (
        xsection_utils.total_height(
            *xsection_utils.get_dimensions(cross_sections, section_range)
        ) - y_bar
    )
    y_tension_max = y_bar

    for x in range(*section_range):
        plate_buckling_dict = section_dict['plate_buckling']
        
        # partition bounds
        x_i = x // DELTA_X
        moment = moment_env[x_i]
        shear = shear_env[x_i]

        if (moment*y_compress_max/I) != 0:
            #check FOS for flexural stress (compression)
            fos_comprs[x_i] = (max_yield_stress_compress) / (moment*y_compress_max/I)
            

            #check FOS for flexural stress (tension)
            fos_tenss[x_i] = (max_yield_stress_tension)/ (moment*y_tension_max/I)

        if shear != 0:
            #check glue with shear
            for glue_tab in section_dict['glue_list']:
                b, Q = glue_tab
                fos_shear_glues[x_i] = max_shear_stress_glue/(shear*Q/(I*b))

            #check centroidal axis with shear
            Q = section_dict['centroidal_Q']
            b = section_dict['centroidal_b']
            CA_shear = shear*Q/(I*b)
            fos_shear_mats[x_i] = max_shear_stress_matboard/(CA_shear)

        #iterate over all failure types for this section of interest defined from x_start, x_end
        for buckling_mode, sub_piece_list in plate_buckling_dict.items(): 
            #iterate over all subpieces for this section of interest defined from x_start, x_end
            for sub_piece in sub_piece_list: 
                t, b = sub_piece[0], sub_piece[1]
                y_bottom_from_bottom = sub_piece[2]
                height = sub_piece[3]

                if buckling_mode == 4 and shear != 0: # shear buckling

                    k=5
                    a = section_dict['diaphragm_dist']
                    yield_crit = k * np.pi ** 2 * E / (12 * (1 - mu ** 2)) * ((t / b) ** 2 + (t / a) ** 2)
                    fos_case4[x_i] = yield_crit/CA_shear
                    continue

                if moment == 0:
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

                
                FOS_thin_plate = (yield_crit)/abs(moment*(y_bottom_from_bottom+height-y_bar)/I)
                if buckling_mode == 1:
                    fos_case1[x_i] = FOS_thin_plate
                elif buckling_mode == 2:
                    fos_case2[x_i] = FOS_thin_plate
                elif buckling_mode == 3:
                    fos_case3[x_i] = FOS_thin_plate
print(fos_comprs)
print(fos_tenss)
print(fos_shear_glues)
print(fos_shear_mats)
print(fos_case1)
print(fos_case2)
print(fos_case3)
print(fos_case4)
fos.plot(xs, fos_comprs)
# fos.plot(xs, fos_tenss)
# fos.plot(xs, fos_shear_glues)
# fos.plot(xs, fos_shear_mats)
# fos.plot(xs, fos_case1)
# fos.plot(xs, fos_case2)
# fos.plot(xs, fos_case3)
# fos.plot(xs, fos_case4)
plt.show()
print(time())
#print(parts[(0, 1201)]['glue_list'][0][1])
#print(f"centroidal Q is {parts[(0, 1201)]['centroidal_Q']}")