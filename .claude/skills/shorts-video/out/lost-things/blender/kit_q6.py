"""Kit of q6 (shots 14, 15): the colossal girl, the toy box with felt slots, the sunrise hilltop, clouds, the lifted street, a small sea-green city.   import kit_q6 as Q
girl()  her Blocky (60 m, U = 11.65); faces -Y; kneels (Q.KNEEL); puffs + daisy clip + yellow dungarees over a striped coral shirt
box(full) -> dict(root=empty, me=(x, z), dog=(x, z)): 20 x 5.6 x 3 m, front glass at local y 0 (looks to -Y), floor of the box at z 0. me / dog = where the feet of the owner of the slot go
hands_to(c, f, xl, y, z, ...) both fists on (+-xl, y, z)  |  hilltop() ground, side hills with houses, heaps  |  clouds()  |  street() the whole lane as one toy piece (root empty)"""
import bpy, bmesh, math, random, json
from mathutils import Vector, Matrix, noise
import world as W
import toolkit as T, blocky as B, blocky_act as A
M, rad, sm, put, V, S, N = B.mat, math.radians, W.sm, W.put, W.V, W.S, W.N
SIL = {k: [(v[i], v[i + 1]) for i in range(0, len(v), 2)] for k, v in dict(me=(-0.52, 0.7, -0.4, 0.69, -0.35, 0.72, -0.34, 0.76, -0.32, 1.05, -0.3, 1.08, -0.28, 1.05, -0.26, 0.82, -0.24, 0.76, -0.21, 0.72, -0.15, 0.7, -0.07, 0.71, 0.08, 0.73, 0.11, 0.76, 0.14, 0.88, 0.1, 1.09, 0.06, 1.59, 0.06, 1.72, 0.07, 1.76, 0.09, 1.76, 0.12, 1.72, 0.2, 1.5, 0.27, 1.4, 0.3, 1.36, 0.36, 1.35, 0.42, 1.37, 0.57, 1.45, 0.6, 1.49, 0.59, 1.57, 0.55, 1.7, 0.51, 1.78, 0.45, 1.92, 0.35, 2.12, 0.33, 2.15, 0.28, 2.15, 0.1, 2.08, -0.02, 2.12, -0.04, 2.17, -0.02, 2.3, -0.03, 2.36, -0.04, 2.43, -0.02, 2.52, -0.02, 2.6, -0.04, 2.63, -0.07, 2.66, -0.12, 2.67, -0.45, 2.66, -0.53, 2.64, -0.56, 2.6, -0.56, 2.43, -0.58, 2.31, -0.55, 2.19, -0.56, 2.13, -0.58, 2.12, -0.68, 2.08, -0.71, 2.08, -0.89, 2.15, -0.92, 2.15, -0.95, 2.13, -1.06, 1.92, -1.2, 1.57, -1.2, 1.49, -1.17, 1.45, -0.98, 1.36, -0.92, 1.36, -0.87, 1.39, -0.81, 1.49, -0.76, 1.63, -0.7, 1.72, -0.68, 1.74, -0.67, 1.7, -0.67, 1.58, -0.69, 1.3, -0.69, 1.19, -0.75, 0.79, -0.74, 0.76, -0.71, 0.74),
    dog=(1.36, 0.98, 1.41, 0.97, 1.48, 0.97, 1.57, 1.01, 1.67, 1.03, 1.7, 1.05, 1.78, 1.15, 1.93, 1.2, 1.98, 1.24, 2.03, 1.3, 2.05, 1.35, 2.04, 1.39, 1.99, 1.41, 1.94, 1.4, 1.85, 1.34, 1.79, 1.33, 1.62, 1.44, 1.52, 1.48, 1.41, 1.54, 1.39, 1.58, 1.38, 1.64, 1.41, 1.9, 1.4, 1.96, 1.37, 2, 1.29, 2.01, 1.08, 2.02, 1.04, 2, 0.99, 1.92, 0.9, 1.88, 0.88, 1.84, 0.89, 1.76, 0.92, 1.7, 0.96, 1.68, 1.06, 1.67, 1.09, 1.65, 1.06, 1.55, 1.11, 1.48, 1.08, 1.41, 1.07, 1.35, 1.11, 1.26, 1.14, 1.14, 1.11, 1.05, 1.12, 1.01, 1.13, 0.99, 1.16, 0.98, 1.27, 0.99, 1.3, 1.02, 1.31, 1.11, 1.33, 1.13, 1.35, 1.1, 1.34, 1.02),
    teddy=(-8.1, 0.69, -7.91, 0.7, -7.75, 0.68, -7.59, 0.7, -7.39, 0.69, -7.27, 0.72, -7.22, 0.76, -7.17, 0.83, -7.14, 0.92, -7.12, 1.09, -7.11, 1.11, -7, 1.19, -6.96, 1.25, -6.93, 1.32, -6.92, 1.4, -6.91, 1.56, -6.93, 1.71, -6.97, 1.79, -7.03, 1.86, -7.08, 1.88, -7.15, 1.89, -7.28, 1.89, -7.3, 1.9, -7.31, 1.92, -7.26, 2.1, -7.26, 2.33, -7.22, 2.53, -7.23, 2.61, -7.26, 2.67, -7.3, 2.72, -7.36, 2.74, -7.45, 2.75, -7.51, 2.74, -7.63, 2.69, -7.7, 2.67, -7.86, 2.68, -7.99, 2.74, -8.06, 2.75, -8.14, 2.74, -8.22, 2.7, -8.25, 2.66, -8.28, 2.6, -8.29, 2.52, -8.27, 2.45, -8.23, 2.32, -8.24, 2.16, -8.22, 2.06, -8.19, 1.95, -8.19, 1.91, -8.22, 1.89, -8.35, 1.89, -8.44, 1.87, -8.53, 1.8, -8.58, 1.7, -8.59, 1.62, -8.6, 1.47, -8.59, 1.4, -8.56, 1.28, -8.51, 1.2, -8.41, 1.13, -8.37, 1.09, -8.35, 0.9, -8.31, 0.79, -8.28, 0.75, -8.21, 0.71),
    mug=(-6.52, 0.96, -5.64, 0.96, -5.56, 0.97, -5.52, 0.99, -5.5, 1.01, -5.46, 1.1, -5.42, 1.14, -5.17, 1.23, -5.06, 1.3, -4.99, 1.38, -4.95, 1.46, -4.93, 1.6, -4.94, 1.76, -4.99, 1.87, -5.03, 1.92, -5.14, 1.99, -5.28, 2.05, -5.38, 2.1, -5.47, 2.19, -5.51, 2.22, -5.58, 2.23, -5.66, 2.24, -6.43, 2.24, -6.58, 2.22, -6.64, 2.19, -6.67, 2.13, -6.68, 2.06, -6.63, 1.18, -6.61, 1.02, -6.58, 0.99),
    duck=(-4.01, 0.84, -3.9, 0.84, -3.69, 0.86, -3.52, 0.92, -3.42, 0.97, -3.32, 1.05, -3.24, 1.14, -3.19, 1.27, -3.19, 1.4, -3.2, 1.49, -3.23, 1.56, -3.26, 1.62, -3.35, 1.72, -3.48, 1.8, -3.66, 1.87, -3.71, 1.91, -3.73, 1.96, -3.75, 2.16, -3.8, 2.26, -3.9, 2.36, -4.01, 2.42, -4.14, 2.46, -4.24, 2.46, -4.41, 2.42, -4.5, 2.36, -4.56, 2.3, -4.63, 2.2, -4.7, 2.02, -4.71, 1.93, -4.68, 1.86, -4.61, 1.75, -4.59, 1.69, -4.59, 1.64, -4.65, 1.49, -4.66, 1.4, -4.65, 1.25, -4.59, 1.11, -4.48, 1, -4.38, 0.94, -4.21, 0.87),
    key=(-2.38, 0.71, -2.32, 0.7, -2.05, 0.73, -2, 0.76, -1.97, 0.83, -1.97, 0.88, -2, 1, -2, 1.11, -2.02, 1.18, -2.06, 1.23, -2.16, 1.25, -2.19, 1.27, -2.21, 1.3, -2.22, 1.35, -2.22, 1.76, -2.21, 1.81, -2.18, 1.86, -2.06, 1.94, -1.98, 2.03, -1.93, 2.13, -1.91, 2.28, -1.92, 2.42, -1.95, 2.5, -2.02, 2.6, -2.11, 2.67, -2.19, 2.71, -2.35, 2.73, -2.42, 2.72, -2.56, 2.69, -2.62, 2.65, -2.71, 2.56, -2.76, 2.46, -2.78, 2.36, -2.78, 2.23, -2.77, 2.13, -2.74, 2.06, -2.67, 1.97, -2.52, 1.86, -2.49, 1.81, -2.48, 1.76, -2.48, 0.84, -2.47, 0.79, -2.45, 0.75, -2.42, 0.72),
    sock=(3.24, 0.74, 3.5, 0.74, 3.65, 0.77, 3.74, 0.82, 3.77, 0.86, 3.8, 0.94, 3.81, 1.03, 3.79, 1.13, 3.74, 1.2, 3.63, 1.27, 3.46, 1.34, 3.33, 1.4, 3.24, 1.48, 3.2, 1.54, 3.15, 1.71, 3.14, 1.83, 3.14, 2.45, 3.12, 2.52, 3.07, 2.55, 2.99, 2.56, 2.66, 2.56, 2.56, 2.55, 2.52, 2.51, 2.5, 2.41, 2.5, 1.98, 2.51, 1.71, 2.55, 1.39, 2.57, 1.25, 2.62, 1.15, 2.77, 0.96, 2.82, 0.9, 2.89, 0.86, 3.15, 0.76),
    boot=(4.09, 0.71, 5.55, 0.7, 5.62, 0.71, 5.67, 0.75, 5.69, 0.79, 5.7, 0.86, 5.68, 1.04, 5.68, 1.26, 5.66, 1.45, 5.66, 2.43, 5.64, 2.52, 5.59, 2.57, 5.5, 2.59, 4.97, 2.59, 4.9, 2.58, 4.85, 2.54, 4.83, 2.5, 4.82, 2.43, 4.82, 1.5, 4.8, 1.44, 4.78, 1.41, 4.74, 1.39, 4.18, 1.39, 4.11, 1.38, 4.06, 1.35, 4.04, 1.32, 4.03, 1.28, 4.02, 1.06, 3.99, 0.84, 4, 0.79, 4.02, 0.75, 4.05, 0.72),
    ball=(6.54, 0.82, 6.6, 0.81, 6.69, 0.82, 6.88, 0.86, 7.01, 0.91, 7.11, 0.97, 7.21, 1.05, 7.32, 1.19, 7.4, 1.34, 7.45, 1.51, 7.47, 1.68, 7.45, 1.85, 7.4, 2.03, 7.31, 2.19, 7.2, 2.32, 7.11, 2.39, 6.97, 2.47, 6.84, 2.51, 6.66, 2.55, 6.59, 2.55, 6.5, 2.54, 6.32, 2.5, 6.14, 2.42, 6.01, 2.33, 5.91, 2.21, 5.82, 2.08, 5.77, 1.94, 5.73, 1.69, 5.75, 1.51, 5.78, 1.4, 5.84, 1.24, 5.94, 1.1, 6.05, 1, 6.24, 0.89, 6.35, 0.85),
    clock=(8.54, 0.91, 8.7, 0.92, 8.84, 0.94, 8.95, 0.99, 9.09, 1.08, 9.21, 1.21, 9.3, 1.36, 9.35, 1.51, 9.36, 1.68, 9.35, 1.85, 9.31, 1.98, 9.24, 2.11, 9.16, 2.21, 9.07, 2.29, 8.95, 2.36, 8.84, 2.41, 8.66, 2.44, 8.51, 2.44, 8.37, 2.41, 8.23, 2.35, 8.09, 2.25, 7.96, 2.12, 7.9, 2, 7.86, 1.89, 7.84, 1.72, 7.85, 1.53, 7.88, 1.41, 7.94, 1.28, 8.05, 1.14, 8.15, 1.05, 8.26, 0.99, 8.37, 0.94),
    kite=(-8.26, 2.98, -8.21, 2.98, -8.19, 2.99, -8.16, 3.05, -8.17, 3.12, -8.21, 3.21, -8.22, 3.27, -8.18, 3.45, -8.17, 3.52, -8.19, 3.72, -8.18, 3.79, -7.86, 4.38, -7.84, 4.47, -7.85, 4.52, -7.88, 4.58, -8.19, 4.96, -8.26, 5.01, -8.31, 5.02, -8.36, 5.01, -8.4, 4.97, -8.67, 4.65, -8.74, 4.55, -8.76, 4.46, -8.74, 4.4, -8.72, 4.33, -8.46, 3.86, -8.37, 3.67, -8.35, 3.55, -8.36, 3.46, -8.4, 3.34, -8.4, 3.22, -8.38, 3.12, -8.34, 3.04, -8.31, 3.01),
    bike=(-6.79, 2.99, -6.72, 2.98, -6.54, 3.01, -6.46, 3.04, -6.38, 3.08, -6.32, 3.14, -6.25, 3.21, -6.16, 3.38, -6.13, 3.41, -6.09, 3.42, -5.95, 3.42, -5.9, 3.43, -5.86, 3.47, -5.82, 3.52, -5.77, 3.69, -5.73, 3.73, -5.69, 3.74, -5.67, 3.73, -5.65, 3.7, -5.64, 3.45, -5.59, 3.29, -5.49, 3.14, -5.36, 3.05, -5.25, 3.01, -5.16, 2.99, -5.07, 2.98, -4.97, 2.99, -4.84, 3.02, -4.78, 3.05, -4.68, 3.12, -4.61, 3.19, -4.53, 3.33, -4.49, 3.46, -4.48, 3.54, -4.49, 3.67, -4.53, 3.81, -4.59, 3.93, -4.66, 4.01, -4.73, 4.06, -4.86, 4.12, -5.05, 4.16, -5.1, 4.18, -5.12, 4.21, -5.16, 4.27, -5.25, 4.59, -5.29, 4.82, -5.33, 4.88, -5.4, 4.91, -5.49, 4.89, -5.66, 4.81, -5.7, 4.75, -5.71, 4.7, -5.68, 4.64, -5.64, 4.62, -5.53, 4.59, -5.49, 4.55, -5.44, 4.4, -5.44, 4.37, -5.46, 4.34, -5.5, 4.33, -5.61, 4.36, -5.75, 4.37, -6.01, 4.33, -6.06, 4.33, -6.09, 4.35, -6.09, 4.38, -6.04, 4.49, -6.04, 4.55, -6.05, 4.61, -6.09, 4.64, -6.19, 4.66, -6.48, 4.66, -6.55, 4.65, -6.59, 4.63, -6.62, 4.6, -6.63, 4.55, -6.62, 4.5, -6.6, 4.46, -6.57, 4.43, -6.43, 4.4, -6.39, 4.36, -6.35, 4.25, -6.35, 4.19, -6.37, 4.14, -6.44, 4.11, -6.69, 4.15, -6.91, 4.13, -6.98, 4.1, -7.06, 4.06, -7.16, 3.99, -7.2, 3.94, -7.26, 3.84, -7.29, 3.75, -7.31, 3.66, -7.32, 3.57, -7.31, 3.48, -7.26, 3.31, -7.17, 3.17, -7.07, 3.08, -6.95, 3.02),
    hat=(-4.26, 3.6, -2.68, 3.6, -2.61, 3.61, -2.56, 3.63, -2.55, 3.66, -2.54, 3.71, -2.56, 3.76, -2.61, 3.79, -2.79, 3.8, -2.83, 3.82, -2.86, 3.84, -2.88, 3.88, -2.9, 4.02, -2.94, 4.23, -2.96, 4.26, -3.02, 4.29, -3.09, 4.3, -3.81, 4.3, -3.89, 4.29, -3.94, 4.26, -3.97, 4.21, -4, 3.98, -4.02, 3.9, -4.04, 3.85, -4.06, 3.82, -4.1, 3.81, -4.28, 3.79, -4.32, 3.77, -4.34, 3.74, -4.35, 3.68, -4.33, 3.64, -4.3, 3.61),
    toycar=(-2.16, 3.02, -1.34, 3.01, -1.3, 3.02, -1.26, 3.05, -1.14, 3.2, -1.12, 3.3, -1.13, 3.64, -1.14, 3.68, -1.21, 3.76, -1.23, 3.81, -1.23, 4.11, -1.22, 4.18, -1.16, 4.25, -1.13, 4.32, -1.13, 4.72, -1.16, 4.79, -1.26, 4.91, -1.33, 4.95, -2.15, 4.95, -2.2, 4.93, -2.23, 4.91, -2.36, 4.76, -2.37, 4.66, -2.37, 4.32, -2.36, 4.28, -2.29, 4.2, -2.27, 4.14, -2.26, 3.85, -2.28, 3.78, -2.34, 3.71, -2.37, 3.64, -2.37, 3.24, -2.34, 3.17, -2.23, 3.05),
    umbrella=(-0.26, 2.97, -0.19, 2.97, -0.12, 3.01, -0.1, 3.05, -0.07, 3.12, -0.07, 3.22, -0.08, 3.46, -0.06, 3.7, 0, 4.66, -0.01, 4.74, -0.06, 4.84, -0.1, 4.97, -0.14, 5.01, -0.18, 5.01, -0.22, 4.97, -0.25, 4.85, -0.3, 4.75, -0.32, 4.7, -0.24, 3.57, -0.24, 3.31, -0.27, 3.24, -0.37, 3.17, -0.39, 3.11, -0.38, 3.06, -0.35, 3.01, -0.3, 2.98),
    guitar=(1.38, 2.94, 1.47, 2.94, 1.57, 2.95, 1.64, 2.98, 1.71, 3.02, 1.77, 3.08, 1.81, 3.15, 1.83, 3.24, 1.84, 3.32, 1.82, 3.46, 1.76, 3.61, 1.75, 3.77, 1.73, 3.84, 1.7, 3.91, 1.59, 4.03, 1.57, 4.08, 1.56, 4.64, 1.59, 4.83, 1.59, 4.92, 1.57, 5.01, 1.55, 5.04, 1.51, 5.06, 1.47, 5.07, 1.4, 5.06, 1.35, 5.04, 1.32, 4.99, 1.31, 4.83, 1.34, 4.64, 1.33, 4.08, 1.31, 4.03, 1.2, 3.91, 1.17, 3.84, 1.15, 3.77, 1.14, 3.61, 1.08, 3.46, 1.06, 3.32, 1.08, 3.17, 1.12, 3.09, 1.16, 3.05, 1.28, 2.96),
    glove=(3.14, 3.09, 3.64, 3.08, 3.68, 3.1, 3.71, 3.12, 3.73, 3.15, 3.74, 3.19, 3.75, 3.37, 3.77, 3.56, 3.77, 4.66, 3.76, 4.74, 3.73, 4.79, 3.66, 4.82, 3.38, 4.82, 3.14, 4.82, 3.09, 4.8, 3.05, 4.76, 3.03, 4.66, 3.03, 4.41, 3.02, 4.35, 2.99, 4.29, 2.8, 4.03, 2.76, 3.95, 2.74, 3.89, 2.75, 3.83, 2.81, 3.76, 2.86, 3.74, 2.98, 3.71, 3, 3.69, 3.02, 3.63, 3.05, 3.16, 3.08, 3.12),
    skate=(4.52, 2.97, 4.97, 2.96, 5.01, 2.98, 5.04, 3, 5.06, 3.02, 5.08, 3.07, 5.08, 4.88, 5.06, 4.98, 5.02, 5.01, 4.98, 5.03, 4.53, 5.03, 4.49, 5.02, 4.46, 5, 4.44, 4.97, 4.42, 4.92, 4.42, 3.12, 4.44, 3.02, 4.48, 2.98),
    case=(5.91, 3.1, 5.99, 3.09, 6.18, 3.12, 6.92, 3.12, 7.13, 3.09, 7.32, 3.12, 7.48, 3.12, 7.52, 3.13, 7.56, 3.16, 7.58, 3.2, 7.59, 3.27, 7.59, 4.41, 7.57, 4.5, 7.53, 4.55, 7.48, 4.56, 6.99, 4.58, 6.95, 4.6, 6.85, 4.71, 6.78, 4.76, 6.68, 4.79, 6.52, 4.8, 6.42, 4.79, 6.31, 4.76, 6.25, 4.71, 6.16, 4.61, 6.13, 4.59, 5.62, 4.56, 5.58, 4.55, 5.54, 4.52, 5.52, 4.49, 5.51, 4.41, 5.51, 3.27, 5.52, 3.2, 5.55, 3.15, 5.59, 3.13),
    shoe=(8.23, 3.15, 8.76, 3.14, 8.83, 3.17, 8.86, 3.22, 8.87, 3.3, 8.87, 4.71, 8.85, 4.81, 8.81, 4.85, 8.77, 4.86, 8.24, 4.86, 8.17, 4.84, 8.14, 4.79, 8.13, 4.71, 8.13, 3.3, 8.15, 3.2, 8.19, 3.16)).items()}   # outlines of the slots (x, z), traced from the real things
TOYS = [('teddy', 1, (0, 0, 0), -7.75, 0.773, 3.697, -0.897, 0.471), ('mug', 4, (0, 0, 0), -6.048, 1.025, 11.275, -0.564, 0.564), ('duck', 0, (0, 0, -35), -3.926, 0.9, 7.812, -0.942, 0.721), ('key', 0, (90, 0, 0), -2.35, 1.758, 7.6, -0.129, -0.023), ('sock', 0, (90, 0, 0), 2.822, 1.607, 4.465, -0.309, -0.004), ('boot', 7, (0, 0, -90), 4.85, 0.778, 5.46, -0.328, 0.328), ('ball', 0, (0, 0, 0), 6.6, 0.88, 6.154, -0.8, 0.8), ('clock', 2, (90, 0, 0), 8.6, 1.68, 5.0, -0.33, -0.025), ('kite', 7, (90, 0, 0), -8.3, 4.354, 1.552, -0.093, -0.012), ('bike', 4, (0, 0, 90), -5.898, 3.056, 1.977, -0.567, 0.567), ('hat', 6, (0, 0, 0), -3.45, 3.654, 4.474, -0.85, 0.85), ('toycar', 0, (90, 0, 0), -1.75, 3.98, 9.0, -0.945, 0.0), ('umbrella', 5, (90, 180, 0), -0.155, 4.152, 1.914, -0.191, 0.0), ('guitar', 1, (90, 180, 0), 1.45, 3.322, 1.695, -0.161, 0.0), ('glove', 3, (90, 180, 0), 3.394, 3.879, 6.337, -0.345, 0.003), ('skate', 5, (90, 0, 0), 4.75, 4.0, 2.635, -0.257, 0.0), ('case', 7, (0, 0, 0), 6.55, 3.18, 3.145, -0.409, 0.37), ('shoe', 2, (90, 0, 0), 8.5, 4.0, 5.714, -1.029, 0.0)]   # kind, colour, rot, x, z, size, y range

# ==================================================================================== THE GIRL
def girl(h=60.0):
    """Colossal girl of about 7: warm brown skin, two black puffs, green daisy clip, yellow dungarees over a coral shirt with cream stripes, kind brown eyes."""
    Y = '#ffc62e'; c = B.Blocky('girl', h, shirt='#ff6a5c', sleeves='#a46a45', accent='#fff0d8', pants=Y, skin='#a46a45', shoes='#fffaf0', hair='#1d1416', hair_style='bun', eyes='#6a3c1c', outfit='stripe'); U = c.U
    for o in list(c.head.children_recursive) + list(c.head.children):
        try:
            if o.name.startswith('girl.bun'): bpy.data.objects.remove(o)
        except ReferenceError: pass
    Hm = bpy.data.materials.get('hair#1d1416'); Bd = M('GirlBand', '#ff5f8a', .5); Ye = M('GirlDung', Y, .9); Yd = M('GirlDungD', '#e09a14', .9); Go = M('GirlButton', '#fff6e0', .35)
    def puffball(k):
        r = random.Random(k); L_ = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.30, .46)) for _ in range(60)]; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        for v in bm.verts: d = v.co.normalized(); b = max(math.sqrt(max(0.0, 1 - (d.angle(q) / w) ** 2)) * w for q, w in L_); v.co = d * (.80 + .50 * b)
        return T.mesh_obj(f'girlpuff{k}', bm, Hm, True)
    for s_ in (-1, 1):
        o = puffball(3 + s_); o.parent = c.head; o.location = (s_ * .92 * U, .10 * U, c.hh + .30 * U); o.scale = (.60 * U,) * 3; o.rotation_euler = (0, 0, s_)
        t = T.cyl(f'girlband{s_}', .30 * U, .30 * U, .16 * U, (s_ * .60 * U, .06 * U, c.hh + .02 * U), Bd, seg=28, rot=(0, rad(s_ * 48), 0)); t.parent = c.head
        # dungaree straps go over the shoulders
        for nm, sz, lo in (('f', (.30, .07, 1.02), (.52, -.545, 1.56)), ('t', (.30, 1.16, .07), (.52, 0, 2.03)), ('b', (.30, .07, 1.30), (.52, .545, 1.42))): B.rbox(f'girlst{nm}{s_}', tuple(a * U for a in sz), (s_ * lo[0] * U, lo[1] * U, lo[2] * U), Ye, c.pelvis, .03 * U)
        T.cyl(f'girlbu{s_}', .13 * U, .13 * U, .07 * U, (s_ * .52 * U, -.62 * U, 1.20 * U), Go, seg=24, rot=(rad(90), 0, 0)).parent = c.pelvis
        c.kn['L' if s_ > 0 else 'R']
    B.rbox('girlbib', (1.46 * U, .10 * U, 1.02 * U), (0, -.55 * U, .80 * U), Ye, c.pelvis, .05 * U); B.rbox('girlwaist', (2.10 * U, 1.12 * U, .46 * U), (0, 0, .20 * U), Ye, c.pelvis, .08 * U)
    B.rbox('girlpock', (.80 * U, .07 * U, .50 * U), (0, -.61 * U, .82 * U), Yd, c.pelvis, .05 * U); B.rbox('girlpk2', (.72 * U, .07 * U, .44 * U), (0, -.625 * U, .82 * U), Ye, c.pelvis, .05 * U)
    cl = W.hair_clip((.34 * U, -.70 * U, c.hh - .02 * U), (74, 0, 0), .78 * U, 0, ) if False else W.hair_clip((0, 0, 0), (0, 0, 0), .80 * U, c.head); cl.location = (.40 * U, -.80 * U, c.hh - .02 * U); cl.rotation_euler = (rad(78), rad(16), rad(24))
    for o in c.root.children_recursive:
        if o.type == 'MESH': o.visible_shadow = True
    c.neck.scale = (1.14,) * 3; c.q = {'L': [40, 10, 0, 30], 'R': [40, 10, 0, 30]}; return c
def _fk(U, sx, q):
    """Hand centre in pelvis space for arm angles q = fwd, out, twist, elbow (degrees)."""
    R = Matrix.Rotation(rad(sx * q[2]), 3, 'Z') @ Matrix.Rotation(rad(-sx * q[1]), 3, 'Y') @ Matrix.Rotation(rad(-q[0]), 3, 'X'); e = Matrix.Rotation(rad(-q[3]), 3, 'X') @ Vector((0, 0, -.86 * U))
    return Vector((sx * 1.5 * U, 0, 1.75 * U)) + R @ (Vector((0, 0, -.75 * U)) + e)
def hands_to(c, f, L, R, y=30.0, P=-6.0, lean=8, head=(0, 0, 0), x=0.0, twist=0, expr=None, bend=0):
    """Kneeling key: hips at (x, y, P), fists' centres at world points L (her left, +X) and R. bend = wished elbow angle (0 = free). Returns the misses."""
    U = c.U; c.root.location = (x, y, P - 2 * U); c.root.rotation_euler = (0, 0, 0); c.pose(ll=(20, 6), rl=(20, 6), lk=100, rk=100, body=(lean, twist, 0), head=head); bpy.context.view_layer.update(); Mi = c.pelvis.matrix_world.inverted(); miss = []
    for sd, sx, t in (('L', 1, L), ('R', -1, R)):
        t = Mi @ Vector(t); q = list(c.q[sd]); cost = lambda q: (_fk(U, sx, q) - t).length / U + .00002 * (q[2] ** 2) + (.0004 * abs(q[3] - bend) if bend else 0) + .00001 * max(0, -q[1]) ** 2; b = cost(q); st_ = 16.0
        while st_ > .05:
            ok = False
            for i in range(4):
                for d in (st_, -st_):
                    n = list(q); n[i] += d
                    if i == 3 and not 0 <= n[3] <= 140 or i == 2 and abs(n[2]) > 60: continue
                    k = cost(n)
                    if k < b - 1e-9: q, b, ok = n, k, True
            if not ok: st_ *= .5
        c.q[sd] = q; miss.append(round((_fk(U, sx, q) - t).length, 2)); c.sh[sd].rotation_euler = (rad(-q[0]), rad(-sx * q[1]), rad(sx * q[2])); c.el[sd].rotation_euler = (rad(-q[3]), 0, 0)
    c.key(f)
    if expr: c.face(f, expr)
    return miss

# ==================================================================================== THE TOY BOX
BW, BH, BD = 20.0, 5.6, 3.0; FELT, BACK = .70, 1.90     # y of the felt front, y of the slot floor
def felt(name, c1, c2):
    g = V.mk(name); a = g.noise(g.tc.outputs['Object'], 26, 1.5); b = g.noise(g.tc.outputs['Object'], 1.1, 1.5); g.L.new(g.mix(g.rng(g.math('ADD', g.math('MULTIPLY', a, .35), g.math('MULTIPLY', b, .65)), .36, .64), c1, c2), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = 1.0; g.p.inputs['Specular IOR Level'].default_value = .05
    bu = g.N.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .02; bu.inputs['Strength'].default_value = .5; g.L.new(a, bu.inputs['Height']); g.L.new(bu.outputs[0], g.p.inputs['Normal']); g.p.inputs['Sheen Weight'].default_value = .3; T.add_haze(g.N, g.L, g.p); return g.m
def glass_mat():
    g = V.mk('BoxGlass'); tr = g.N.new('ShaderNodeBsdfTransparent'); gl = g.N.new('ShaderNodeEmission'); P = g.xyz(g.tc.outputs['Object']); d = g.math('ADD', P['X'], g.math('MULTIPLY', P['Z'], .55)); w = g.math('FRACT', g.math('DIVIDE', d, 6.3)); s1 = g.math('MULTIPLY', g.rng(w, .10, .13), g.rng(w, .26, .23)); s2 = g.math('MULTIPLY', g.rng(w, .30, .315), g.rng(w, .36, .345))
    gl.inputs[0].default_value = (*B.lin('#fff4e4'), 1); gl.inputs[1].default_value = T.gain() * .9; ms = g.N.new('ShaderNodeMixShader'); lp = g.N.new('ShaderNodeLightPath'); fz = g.rng(P['Z'], 2.4, 5.2, .15, 1.0); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', g.math('MAXIMUM', s1, g.math('MULTIPLY', s2, .8)), fz), g.math('MULTIPLY', lp.outputs['Is Camera Ray'], .20)), ms.inputs[0])
    g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(gl.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def box(loc=(0, 9, 0)):
    e = B.empty('ToyBox', loc); Wd = N.wood('BoxWood', '#b8703a', '#cf8a4c'); Dk = felt('BoxFloor', '#2a7d88', '#328f99'); Fe = felt('BoxFelt', '#27b3a4', '#3ccab8'); t = .42; o = []
    o += [B.rbox('bb', (BW, BD, t), (0, BD / 2, t / 2), Wd, None, .10), B.rbox('bt', (BW, BD, t), (0, BD / 2, BH - t / 2), Wd, None, .10), B.rbox('bk', (BW - .1, .3, BH - .1), (0, BD - .15, BH / 2), Wd, None, .05)] + [B.rbox('bs', (t, BD, BH - .02), (s_ * (BW / 2 - t / 2), BD / 2, BH / 2), Wd, None, .10) for s_ in (-1, 1)]
    for s_, u, c in ((-1, 0, '#ff4f5e'), (1, 0, '#4a7aff'), (-1, 1, '#ffd23f'), (1, 1, '#4fd06a')): o.append(B.rbox('co', (1.5, BD + .24, 1.5), (s_ * (BW / 2 - .62), BD / 2, .62 + u * (BH - 1.24)), M('BoxC' + c, c, .35), None, .22))
    o += [B.rbox('flo', (BW - .8, .10, BH - .8), (0, BACK + .05, BH / 2), Dk, None, .01)]
    # felt board with holes: a filled 2D curve
    cu = bpy.data.curves.new('Felt', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = (BACK - FELT) / 2; cu.bevel_depth = .035; cu.bevel_resolution = 1; hw, z0, z1 = BW / 2 - t, t, BH - t
    for pts in [[(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]] + list(SIL.values()):
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for p, q in zip(sp.points, pts): p.co = (*q, 0, 1)
    cu.materials.append(Fe); fo = bpy.data.objects.new('Felt', cu); T.link(fo); fo.rotation_euler = (rad(90), 0, 0); fo.location = (0, (FELT + BACK) / 2, 0); o.append(fo)
    # what tells you WHO is missing: my round glasses, my red shoe and my striped sock, a little red collar for him
    y = BACK - .03; Og, Rd, Gr, Wh = M('SlotSpec', '#ff9a2e', .5, emit=.45), M('SlotShoe', '#e8303c', .8, emit=.35), M('SlotSock', '#3fc06a', .9, emit=.3), M('SlotWh', '#fffaf0', .9, emit=.3)
    for s_ in (-1, 1): o.append(T.tube('sg', [(-.3 + s_ * .145 + .115 * math.cos(a), y, 2.32 + .115 * math.sin(a)) for a in [k * math.tau / 24 for k in range(25)]], .026, Og))
    o.append(T.box('sg2', (.06, .03, .025), (-.3, y, 2.34), Og)); o.append(B.rbox('ss', (.33, .10, .10), (-.3 - .25, y, .835), Rd, None, .03)); o += [T.box('sk', (.30, .10, .045), (-.3 + .25, y, .81 + k * .045), (Gr, Wh)[k % 2]) for k in range(4)]
    me = W.join(o, 'P_toybox'); put(me, (0, 0, 0), (0, 0, 0), 1, e)
    for kd, k, rot, x, z, s_, a, b in TOYS: W.item(kd, (x, max(.12, min(.52, BACK - .06 - (b - a))) - a, z), rot, s_, k, e)
    gl = T.box('BoxGlass', (BW - 2 * t, .03, BH - 2 * t), (0, .10, BH / 2), glass_mat()); gl.parent = e; gl.visible_shadow = False; gl.visible_diffuse = False
    return dict(root=e, glass=gl, me=(-.3, .75), dog=(1.449, 1.005))

# ==================================================================================== THE HILLTOP AT SUNRISE
def gz(x, y, ledge=9.0):
    p = sm(ledge + 2.4, ledge, y) * sm(70, 17, abs(x)) * sm(-90, -20, y); n = W.n2
    v = -17 + 26 * sm(20, 62, abs(x)) * (1 + .5 * n(x, y, 34, 2)) + 7 * n(x, y, 46, 5) * sm(14, 40, abs(x)) + 52 * sm(110, 420, y) * (1 + .5 * n(x, y, 90, 8)) + (22 + 3.5 * n(x, y, 9, 4)) * math.exp(-((y - 24.0) / 4.2) ** 2) * sm(46, 24, abs(x))      # the ridge she kneels behind
    return (.25 * n(x, y, 7, 1) * sm(2.5, 8, abs(x)) + 1.6 * sm(7, 17, abs(x))) * p + v * (1 - p)
def setup(spp=16, pct=100):
    N.PAL['sunrise'] = ('#5f74e0', '#ff9db4', '#ffdf96', '#ffb878', '#c4b4ee', .80, (5.2, (1.0, .74, .44)), 14, 8, ('#ffc4a4', 90, 2000, .60), 0, '#fff0cc', 1.0)
    s = W.setup('sunrise', spp, pct); W.state(None, 0.0, 0.0, .5); return s
def lights(front=3.1, back=6.0):
    sun = W.H['sun']; sun.rotation_euler = (rad(90 - 24), 0, rad(180 + 34)); sun.data.energy = back; sun.data.color = B.lin('#ffcf8a')
    s2 = T.sun(elev=30, azim=-24, energy=front, color=B.lin('#ffe0c8'), angle=6); s2.name = 'FillSun'; return sun, s2
def dawn(f0, f1, F, fill, low):
    """Opens in the light of shot 13 (navy sky with stars, pink-gold glow low behind) and brightens to sunrise between keys f0 and f1."""
    W.H['key'] = ((6.0, B.lin('#ffcf8a')), (4.2, B.lin('#ff9a8a')))
    for f in list(range(1, int(f1) + 3, 2)) + [F + 4]:
        n = 1 - sm(f0, f1, f); W.state(f, n, None, .4 + .6 * n); fill.data.energy = 3.1 - 1.5 * n; fill.data.color = [a * (1 - n) + b * n for a, b in zip(B.lin('#ffe0c8'), B.lin('#c0b0ff'))]
        fill.data.keyframe_insert('energy', frame=f); fill.data.keyframe_insert('color', frame=f); k = low.data.materials[0].node_tree.nodes['K'].outputs[0]; k.default_value = .25 + .75 * n; k.keyframe_insert('default_value', frame=f)
def halo(loc, r=60, k=1.0, name='Halo', cols=('#fff6d0', '#ffd890', '#ffa86a')):
    g = V.mk(name); k = g.val('K', k); P = g.xyz(g.tc.outputs['Object']); d = g.math('SQRT', g.math('ADD', g.math('POWER', P['X'], 2), g.math('POWER', P['Y'], 2))); a = g.math('POWER', g.rng(d, 1.0, .0), 1.6); tr = g.N.new('ShaderNodeBsdfTransparent'); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(d, [(0, cols[0]), (.35, cols[1]), (1, cols[2])]), em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.15; ms = g.N.new('ShaderNodeMixShader'); lp = g.N.new('ShaderNodeLightPath')
    g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', a, k), lp.outputs['Is Camera Ray']), ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0); o = T.mesh_obj(name, bm, g.m); o.location = loc; o.scale = (r, r, r); o.rotation_euler = (rad(90), 0, 0); o.visible_shadow = False; return o
def tuft():
    def mk_():
        bm = bmesh.new(); r = random.Random(4)
        for k in range(9):
            a = r.uniform(0, 6.28); h = r.uniform(.12, .26); d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)) * .018; b = d * r.uniform(0, .06); v = [bm.verts.new(p) for p in (b - w, b + w, b + d * h * .25 + w * .7 + Vector((0, 0, h * .6)), b + d * h * .25 - w * .7 + Vector((0, 0, h * .6)), b + d * h * .6 + Vector((0, 0, h)))]; bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
        return [T.mesh_obj('t', bm, W.two('TuftG', '#58b84e', '#8fdc5a', 3, .9))]
    return W._once('P_tuft', mk_)
def daisy():
    return W._once('P_daisy', lambda: [T.cyl('s', .008, .008, .22, (0, 0, .11), M('TuftS', '#4fae4a', .9), seg=5)] + [T.sphere('p', .035, (.05 * math.cos(q), .05 * math.sin(q), .22), M('ClipW', '#fffaf0', .4), (1, 1, .35), 8, 5) for q in [j * math.tau / 6 for j in range(6)]] + [T.sphere('h', .03, (0, 0, .23), M('ClipY', '#ffd23f', .4), (1, 1, .6), 8, 5)])
def hilltop(houses=True, ledge=9.0, things=95, keep=lambda x, y: abs(x) > 2.3 - .8 * (y < -2.4)):
    xs = [120 * (t := i / 90 * 2 - 1) * abs(t) ** 1.1 * 3 for i in range(91)]; ys = [-60 + 5 * i for i in range(10)] + [-10 + .8 * i for i in range(22)] + [7.6 + .4 * i for i in range(16)] + [14 + 1.0 * i for i in range(17)] + [34 + 5 * i for i in range(20)] + [134 + 16 * i for i in range(22)]
    bm = bmesh.new(); g_ = [[bm.verts.new((x, y, gz(x, y, ledge))) for y in ys] for x in xs]; [bm.faces.new((g_[i][j], g_[i + 1][j], g_[i + 1][j + 1], g_[i][j + 1])) for i in range(len(xs) - 1) for j in range(len(ys) - 1)]
    T.mesh_obj('Hill', bm, W.two('HillG6', '#54b04c', '#86d058', .35, .95), True); r = random.Random(8)
    for k in range(420):
        x, y = r.gauss(0, 5.5), r.uniform(-7, 8.6)
        if -9 < x < 9: q = put(tuft() if k % 6 else daisy(), (x, y, gz(x, y, ledge) - .01), (0, 0, r.uniform(0, 6)), r.uniform(.7, 1.3))
    Sn = W.two('PathSt', '#f0cfa0', '#e0b888', 2, .9)                          # a worn path to the edge
    for k in range(28): y = -7 + k * .53; B.rbox(f'st{k}', (r.uniform(.5, .9), r.uniform(.34, .5), .10), (.55 * math.sin(y * .5) + (-.35 if k % 2 else .35), y, .0), Sn, None, .04, (0, 0, r.uniform(-.4, .4)))
    for o in W.scatter(things, (-8, 8, -5.6, 8.4), 12, z=lambda y: 0, keep=keep): o.location.z = gz(o.location.x, o.location.y, ledge) + .02
    for x, y, R, h_, sd in ((-13.5, 3.5, 6.5, 5.6, 3), (14, 4.5, 6.8, 6.2, 8)): W.pile((x, y, gz(x, y, ledge) - .7), R, h_, 1, 150, sd, 1.5)
    if houses:
        for k, x, y, q in ((1, -20.5, 20, 3.6), (3, -12.2, 18, 2.2), (0, -4.4, 15, 3.2), (6, 3.6, 15.5, 4.4), (5, 11.6, 18, 2.6), (2, 20, 20, 3.4)): me = W.house_mesh(k); h_ = max(v.co.z for v in me.vertices); put(me, (x, y + ledge - 9, q - h_), (0, 0, rad(-x * .8)), 1)      # roofs just below the edge
        for k in range(46):
            sd = -1 if k % 2 else 1; x = sd * r.uniform(27, 92); y = r.uniform(18, 120); z = gz(x, y, ledge); put(W.house_mesh(k), (x, y, z - .8), (0, 0, rad(-sd * r.uniform(0, 40))), 1)
            if k % 2: put(V.tree_mesh(k), (x + 8, y - 4, gz(x + 8, y - 4, ledge) - .3), (0, 0, k), 1.6)
def cloud_mat(): return V.puff_mat('Cloud6', '#d8a8d8', '#fff2e0', None, .30)
def cloud(loc, s, seed=0, n=9, name='cl'):
    """One long soft cumulus, flat below. Returns its root (key location to let it drift)."""
    r = random.Random(seed); e = B.empty(f'{name}{seed}', loc); m = cloud_mat()
    for k in range(n):
        x = r.uniform(-1, 1); w = 1 - .72 * abs(x); o = put(S.puff(r.randrange(5), m), (x * s * 1.5, r.uniform(-.3, .3) * s, w * s * .22 + r.uniform(-.05, .05) * s), (r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(0, 6)), 1, e); q = s * .62 * w * r.uniform(.85, 1.15); o.scale = (q * 1.15, q, q * .78); o.visible_shadow = False
    return e

# ==================================================================================== THE WHOLE STREET, LIFTED
def sea_city():
    """Small sea-green domed city on a rock (about 14 m wide, 20 m high)."""
    def mk_():
        G, Go, Wh, R = M('AtlG', '#2fc8a8', .3), M('AtlGold', '#ffc84a', .25, .6), M('AtlW', '#e8fff4', .4), W.two('AtlR', '#5a6a9a', '#7a8ac0', .4, .9); Wn = B.glow('AtlWin', '#ffe9a0', 1.6); o = [T.cyl('r', 7.4, 6.4, 2.4, (0, 0, 1.0), R, seg=11), T.cyl('b', 6.2, 6.0, .7, (0, 0, 2.5), Wh, seg=32)]
        def tower(x, y, r, h, z=2.8): o.extend([T.cyl('t', r * .72, r * .72, h, (x, y, z + h / 2), Wh, seg=20), T.cyl('c', r, r, .35, (x, y, z + h), Go, seg=24), T.sphere('d', r * .86, (x, y, z + h + .15), G, (1, 1, 1.05), 24, 14), T.cyl('s', .10, .02, r * .9, (x, y, z + h + r * 1.35), Go, seg=8)] + [T.cyl('co', .13 * r, .13 * r, h, (x + r * .86 * math.cos(q), y + r * .86 * math.sin(q), z + h / 2), Wh, seg=8) for q in [j * math.tau / 10 for j in range(10)]] + [T.box('w', (.3 * r, .1, h * .5), (x + dx * r, y - r * .73, z + h * .45), Wn) for dx in (-.3, .3)])
        tower(0, .5, 3.0, 6.5); tower(-4.0, -1.0, 1.6, 3.6); tower(4.0, -1.2, 1.7, 4.4); tower(-2.6, 3.2, 1.4, 7.5); tower(2.8, 3.0, 1.3, 6.4); tower(0, -4.0, 1.1, 2.0); return o
    return W._once('P_seacity', mk_)
def street(s=.34):
    """The lane as one lifted piece: houses in a row along X with their porches to -Y, road, lamps, people, the mountain left, the sea-green city right. Root = middle of its underside edge; real sizes x s."""
    e = B.empty('Street'); e.scale = (s,) * 3; L_, y0, y1 = 33.0, -12.0, 11.0; add = lambda me, l, rz=0, k=1: put(me, l, (0, 0, rad(rz)), k, e); Gr = W.two('HillG6', '#54b04c', '#86d058', .35, .95); Ea = W.two('Earth6', '#8a5636', '#a86c44', .5, .95)
    bm = bmesh.new(); nx, ny = 44, 16; f_ = lambda i, j: (-L_ + 2 * L_ * i / nx + (1.2 * noise.noise(Vector((j * .5, i // nx, 3))) if i in (0, nx) else 0), y0 + (y1 - y0) * j / ny + (1.0 * noise.noise(Vector((i * .35, j // ny, 7))) if j in (0, ny) else 0))
    top = [[bm.verts.new((*f_(i, j), 0)) for j in range(ny + 1)] for i in range(nx + 1)]; bot = [[bm.verts.new((*[a * (1 - .10 * (1 if k else 1)) for k, a in enumerate(f_(i, j))], -1.6 - 3.2 * max(0, (1 - abs(i / nx * 2 - 1) ** 3) * (1 - abs(j / ny * 2 - 1) ** 2)) * (.7 + .8 * noise.noise(Vector((i * .33, j * .4, 1)))))) for j in range(ny + 1)] for i in range(nx + 1)]
    ft = [bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])) for i in range(nx) for j in range(ny)]; [bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j])) for i in range(nx) for j in range(ny)]
    for i in range(nx): bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0])); bm.faces.new((top[i][ny], top[i + 1][ny], bot[i + 1][ny], bot[i][ny]))
    for j in range(ny): bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j])); bm.faces.new((bot[nx][j], bot[nx][j + 1], top[nx][j + 1], top[nx][j]))
    for q in ft: q.material_index = 1
    o = T.mesh_obj('StreetGround', bm, Ea); o.data.materials.append(Gr); o.parent = e
    Rd = W.BT.tex_mat('LaneRoad', '#7a6f98', '#8a7ea8', '#5a5078', scale=1.3, bw=.5, rh=.28, msize=.02, offset=.5, rough=.8); Pv = M('PaveS', '#f0d8b8', .8); Kb = M('RowTrim', '#fffaf0', .5)
    for sz, l, m in (((2 * L_ - .8, 6.2, .3), (0, -7.4, .05), Rd), ((2 * L_ - .8, 1.7, .36), (0, -3.4, .10), Pv), ((2 * L_ - .8, 1.2, .36), (0, -11.0, .10), Pv), ((2 * L_ - .8, .2, .44), (0, -4.3, .10), Kb), ((2 * L_ - .8, .2, .44), (0, -10.4, .10), Kb)): b = T.box('sr', sz, l, m); b.parent = e
    for i, k in enumerate((2, 0, 1, 5, 6)): add(W.house_mesh(k), (-15.6 + 7.8 * i, 0, .1))
    for i in range(4): put(W.lamp(0, 0).data, (-18 + 11.5 * i, -4.0, .2), (0, 0, 0), 1, e)
    for o in [o for o in bpy.data.objects if o.name.startswith('P_rlamp') and o.parent is None]: bpy.data.objects.remove(o)
    p = W.pile((0, 0, 0), 9.0, 17.0, .60, 200, 6, 2.3); g = B.empty('StPile', (-25.0, 1.5, 0), e)
    for q in (p['fill'], p['cap'], *p['items']): q.parent = g
    add(sea_city(), (25.6, -1.5, -.2), 0, 1.0); r = random.Random(5); loose = []
    for k in range(44):
        kd = r.choice(W.BIG); q = W.item(kd, (r.uniform(-20, 18), r.uniform(-10.6, -4.6), .25), (0, 0, r.uniform(0, 360)), 1.9 * W.ENL.get(kd, 1), r.randrange(9), e); loose.append(q)
    for q, (x, rz) in enumerate(((-15, 10), (-9.5, -12), (-6, 14), (-1.5, 0), (3, -8), (8.6, 12), (13, -14), (18.5, 6), (-19, 20))): c = W.crowd([(x, -3.4, .3, rz)], ('cheer', 'wave_a', 'stand', 'point'), ('open', 'smile'), q, 4)[0]; c.parent = e; c.scale = (1.7,) * 3
    return e, loose
def thumbs(c):
    """A thumb on each of her fists (hooks over the edge of what she holds)."""
    U = c.U; return [B.rbox(f'girlth{sd}', (.30 * U, .52 * U, .30 * U), (sx * -.12 * U, -.56 * U, -.98 * U), M('skin#a46a45', '#a46a45'), c.el[sd], .12 * U) for sd, sx in (('L', 1), ('R', -1))]
