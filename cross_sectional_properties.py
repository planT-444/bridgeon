import numpy as np

def y_bar(widths, heights, bottom_ys):
    centroidal_axes = 0.5*heights + bottom_ys
    areas = heights*widths
    return np.sum(areas*centroidal_axes)/np.sum(areas)

def I(widths, heights, bottom_ys):
    centroidal_axes = 0.5*heights + bottom_ys
    areas = heights*widths
    return np.sum(widths*heights**3/12) + np.sum(areas * (centroidal_axes-y_bar)**2)