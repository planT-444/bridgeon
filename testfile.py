import numpy as np

#First row width, second row height, 3rd row y-bar from bottom
#4th row start_x, 5th row end_x
'''
For load case in load cases
Calculate reaction forces
Generate SFD, BMD
For each cross-section zone
    Return failure P, loc, due to buckling
    Return failure P, loc, due to compression
    Return failure P, loc, due to tension
    For each sub-section of each cross section
        Return failure P, loc, due to buckling
    For loc at centroidal axis
        Return failure P due to shear
    For loc at glue
        Return failure  P due to shear
        - 
For load in load cases (calculate) -> Generate envelope for BMD, SFD
For cross-section zones
For relevant envelope section
    Find worst-case flexural stress due from worst-case moment
    Find worst-case shear
    Return failure P, loc due to yield (tension, compression)
    For glue-zone
        Return failure P, loc due to shear
    For sub-section zone
        Return failure P, loc due to plate buckling
        Return  
'''
#Each cross section:
#1st item:
#2nd item:
#3rd item:
#4th item: x_start
#5th item: x_end

#dictionary of cross sections
#key: x_start, x_end
#value: list of pieces

#list of pieces contains multiple lists
#each list has [height, width, y_bottom_from_bottom]
x_value_list = []
bmd_env_list = []
sfd_env_list = []

max_yield_stress_compress = 6 #MPa
max_yield_stress_tension = 30 #MPa
max_shear_stress_matboard = 4 #MPa
max_shear_stress_glue = 2 #MPa
mu = 0.2 #listed as unitless
E = 4000 #Mpa

return_dict = {}

#top, bottom, flange left, flange right, left side, right side, left glue tab, right glue tab
heights = np.array([
    1.27,
    1.27,
    1.27,
    1.27,
    75-1.27,
    75-1.27,
    1.27,
    1.27,
])
widths = np.array([
    80,
    80,
    10,
    10,
    1.27,
    1.27,
    5,
    5
])
bottom_ys = np.array([
    75,
    0,
    75,
    75,
    1.27,
    1.27,
    75-1.27,
    75-1.27
])
centroidal_axes = 0.5*heights + bottom_ys
areas = heights*widths
y_bar = np.sum(areas*centroidal_axes)/np.sum(areas)
I = np.sum(widths*heights**3/12) + np.sum(areas * (centroidal_axes-y_bar)**2)
print(centroidal_axes)
print(I, y_bar)


parts = {
    (0, 2): { #(x_start, x_end)
        #Key: Failure type
        #Value: #list of sub-pieces of tuple form
        # (height, width, y_bottom_from_bottom, thickness, b, stress_mode)
        1:[(1.27, 80, 75-0.5*1.27, 1.27, 80, "compress"),(1.27, 80, 0.5*1.27, 1.27, 80, "tension")], #two sides restrained, constant #Top (no flange), bottom
        2:[(1.27, 10, 75-0.5*1.27, 1.27, "compress")], #one side restrained, constant stress #Flanges
        3:[(75, 1.27, 0.5*75, 1.27, 75-y_bar, "compress")], #two sides restrained, linear varying stress #sides
        4:[(75, 1.27, 0.5*75, 1.27, 75, "N/A")],
        5:[] #don't care about buckling, glue tabs basically
    },
    (2, 3): {
        1:[],
        2:[],
        3:[],
        4:[],
        5:[]
    }
}
glue_list = [
    (10, 200) #length of glue strip, Q for that glue
]

for part_section in parts.items():
    x_start, x_end = part_section[0]
    part_dict = part_section[1]

    #calculate I, y_bar from get_sectional_properties() <- note, uhhhh just input manually?
    I = float(input("Please input I for the partition between {x_start} and {x_end}: "))
    y_bar = float(input("Please input y_bar for the partition between {x_start} and {x_end}: "))

    #Create another vector within the partition
    #get the maximum moment from moment envelope in this partition
    #moment_max =
    #get the maximum shear from shear envelope in this partition
    #shear_max =

    #check FOS for buckling in global compression
    y_compress_max = float(input("please input distance from top of beam to y_bar for this partion between {x_start} and {x_end}: "))
    y_tension_max = float(input("please input distance from bottom of beam to y_bar for this partion between {x_start} and {x_end}: "))
    FOS_whole_flex_stress_compression = (max_yield_stress_compress) / (moment_max*y_compress_max/I)
    return_dict[f"FOS_whole_flex_stress_compression (xstart is {x_start})"] = FOS_whole_flex_stress_compression

    #check FOS for buckling in yield compression
    FOS_whole_flex_stress_tension = (max_yield_stress_tension)/ (moment_max*y_tension_max/I)
    return_dict[f"FOS_whole_flex_stress_tension (xstart is {x_start})"] = FOS_whole_flex_stress_tension

    #check glue with shear
    for glue_tab in glue_list:
        b = glue_tab[0]
        Q = glue_tab[1]

        FOS_glue = max_shear_stress_glue/(shear_max*Q/(I*b))
        return_dict[f"FOS_glue (glue_tab is {glue_tab}): "] = FOS_glue

    #check centroidal axis with shear
    Q = int(input("Please enter Q (mm³) at the centroidal axis: "))
    b = int(input("Please enter b (mm) at the centroidal axis: "))
    FOS_CA_shear = shear_max*Q/(I*b)
    return_dict[f"FOS_CA_shear: "] = FOS_glue

    for tuple in part_dict.items(): #iterate over all failure types for this section of interest defined from x_start, x_end
        buckling_mode = tuple[0]
        sub_piece_list = tuple[1]

        for sub_piece in sub_piece_list: #iterate over all subpieces for this section of interest defined from x_start, x_end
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
                yield_crit = k * 3.14159 ** 2 * E / (12 * (1 - mu ** 2)) * ((t / b) ** 2 + (t / a) ** 2)
                FOS_thin_plate_shear = max_shear_stress_matboard/(yield_crit)
                return_dict[f"FOS_thin_plate_shear (piece is {sub_piece}): "] = FOS_thin_plate_shear

            #else, check for thin-plate buckling (non-shear)
            elif buckling_mode == 1: # Restrained on 2 sides, constant stress
                k=4
                yield_crit = k*3.14159**2*E/(12*(1-mu**2))*(t/b)**2
            elif buckling_mode == 2: # Restrained on 1 side, constant stress
                k=0.425
                yield_crit = k*3.14159**2*E/(12*(1-mu**2))*(t/b)**2
            elif buckling_mode == 3: # Restrained on 2 sides, linear varying stress
                k=6
                yield_crit = k * 3.14159 ** 2 * E / (12 * (1 - mu ** 2)) * (t / b) ** 2

            if stress_mode == "compress":
                FOS_thin_plate = max_yield_stress_compress/(yield_crit)
            elif stress_mode == "tension":
                FOS_thin_plate = max_yield_stress_tension/(yield_crit)
            else:
                print("ERROR: {stress_mode} not recognized as a valid stress mode")
            return_dict[f"FOS_thin_plate (piece is {sub_piece}): "] = FOS_thin_plate

for tuple in return_dict.items():
    print(tuple[0], tuple[1])