import numpy as np

def y_bar(widths, heights, bottom_ys):
    centroidal_axes = 0.5*heights + bottom_ys
    areas = heights*widths
    return np.sum(areas*centroidal_axes)/np.sum(areas)

def I(widths, heights, bottom_ys):
    centroidal_axes = 0.5*heights + bottom_ys
    y_bar_ = y_bar(widths, heights, bottom_ys)
    areas = heights*widths
    return np.sum(widths*heights**3/12) + np.sum(areas * (centroidal_axes-y_bar_)**2)

def total_height(widths, heights, bottom_ys):
    return max(bottom_ys[i] + heights[i] for i in range(len(heights)))

def Q(widths, heights, bottom_ys, y_interest):
    y_barr = y_bar(widths, heights, bottom_ys)
    Q_res = 0
    for i in range(len(heights)):
        width = widths[i]
        height = heights[i]
        bottom_y = bottom_ys[i]
        if bottom_y + height <= y_interest:
            continue
        if bottom_y < y_interest:
            height = bottom_y + height - y_interest
            bottom_y = y_interest
            
        cur_centroid = bottom_y + height / 2
        Q_res += width * height * abs(y_barr - cur_centroid)
    return Q_res

def get_dimensions(cross_sections, section_range):
    return [cross_sections[section_range][k] for k in ('widths', 'heights', 'bottom_ys')]