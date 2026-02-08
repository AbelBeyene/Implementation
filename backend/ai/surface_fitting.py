"""
Geometric surface fitting using RANSAC and least squares optimization.
"""
import numpy as np
from sklearn.linear_model import RANSACRegressor
from scipy.optimize import least_squares
from typing import List, Tuple, Dict, Any, Optional

class SurfaceFitter:
    """Fits geometric primitives to point clouds"""

    @staticmethod
    def fit_plane(points: np.ndarray) -> Dict[str, Any]:
        """
        Fit a plane using RANSAC.
        Equation: ax + by + cz + d = 0
        Returns: normal vector [a, b, c], point on plane, and residuals.
        """
        if len(points) < 3:
            return {'type': 'PLANE', 'error': 'Not enough points'}

        # Plane fitting using RANSAC
        # z = ax + by + d
        X = points[:, :2]
        y = points[:, 2]

        ransac = RANSACRegressor(min_samples=3, residual_threshold=0.01)
        try:
            ransac.fit(X, y)
            inlier_mask = ransac.inlier_mask_
            
            # Plane normal from coefficients (a, b, -1)
            # z = c0*x + c1*y + intercept -> c0*x + c1*y - z + intercept = 0
            a, b = ransac.estimator_.coef_
            c = -1
            d = ransac.estimator_.intercept_
            
            normal = np.array([a, b, c])
            normal = normal / np.linalg.norm(normal)
            
            # A point on the plane (x=0, y=0, z=intercept)
            point = np.array([0, 0, d])
            
            # Calculate RMSE
            residuals = np.abs(np.dot(points - point, normal))
            rmse = np.sqrt(np.mean(residuals**2))

            return {
                'type': 'PLANE',
                'normal': normal.tolist(),
                'point': point.tolist(),
                'rmse': float(rmse),
                'inliers': int(np.sum(inlier_mask))
            }
        except Exception as e:
            return {'type': 'PLANE', 'error': str(e)}

    @staticmethod
    def fit_cylinder(points: np.ndarray) -> Dict[str, Any]:
        """
        Fit a cylinder using non-linear least squares.
        Returns: axis vector, point on axis, radius, and residuals.
        """
        if len(points) < 5:
            return {'type': 'CYLINDER', 'error': 'Not enough points'}

        # Initial guess: centroid and principal axis via PCA
        centroid = np.mean(points, axis=0)
        u, s, vh = np.linalg.svd(points - centroid)
        axis_guess = vh[0] # Principal component
        
        # Estimate radius as mean distance to axis
        vecs = points - centroid
        projections = np.dot(vecs, axis_guess)
        dist_sq = np.sum(vecs**2, axis=1) - projections**2
        radius_guess = np.mean(np.sqrt(np.maximum(dist_sq, 0)))

        # Parameters: [px, py, pz, ax, ay, az, r]
        # p: point on axis, a: axis vector, r: radius
        x0 = np.concatenate([centroid, axis_guess, [radius_guess]])

        def cylinder_residuals(params, points):
            p = params[:3]
            a = params[3:6]
            r = params[6]
            
            # Normalize axis
            a = a / (np.linalg.norm(a) + 1e-6)
            
            vecs = points - p
            projections = np.dot(vecs, a)
            dist_sq = np.sum(vecs**2, axis=1) - projections**2
            dist = np.sqrt(np.maximum(dist_sq, 0))
            
            return dist - r

        try:
            res = least_squares(cylinder_residuals, x0, args=(points,), loss='soft_l1')
            
            p = res.x[:3]
            a = res.x[3:6]
            r = res.x[6]
            a_norm = a / np.linalg.norm(a)
            
            rmse = np.sqrt(np.mean(res.fun**2))

            return {
                'type': 'CYLINDER',
                'axis': a_norm.tolist(),
                'point': p.tolist(),
                'radius': float(r),
                'rmse': float(rmse)
            }
        except Exception as e:
            return {'type': 'CYLINDER', 'error': str(e)}

    @staticmethod
    def fit_sphere(points: np.ndarray) -> Dict[str, Any]:
        """
        Fit a sphere using least squares.
        Returns: center, radius, residuals.
        """
        if len(points) < 4:
            return {'type': 'SPHERE', 'error': 'Not enough points'}

        # Initial guess: centroid and mean distance
        centroid = np.mean(points, axis=0)
        radii = np.linalg.norm(points - centroid, axis=1)
        feature_radius = np.mean(radii)

        x0 = np.concatenate([centroid, [feature_radius]])

        def sphere_residuals(params, points):
            c = params[:3]
            r = params[3]
            dist = np.linalg.norm(points - c, axis=1)
            return dist - r

        try:
            res = least_squares(sphere_residuals, x0, args=(points,), loss='soft_l1')
            
            c = res.x[:3]
            r = res.x[3]
            rmse = np.sqrt(np.mean(res.fun**2))

            return {
                'type': 'SPHERE',
                'center': c.tolist(),
                'radius': float(r),
                'rmse': float(rmse)
            }
        except Exception as e:
            return {'type': 'SPHERE', 'error': str(e)}

    @staticmethod
    def best_fit(points: List[List[float]], type_hint: str = None) -> Dict[str, Any]:
        """
        Attempt to fit the suggested geometry type or find best match.
        """
        pts = np.array(points)
        if len(pts) == 0:
            return {'type': 'UNKNOWN', 'error': 'No points'}

        # If hint provided, try that first
        if type_hint == 'PLANAR' or type_hint == 'PLANE':
            return SurfaceFitter.fit_plane(pts)
        elif type_hint == 'CYLINDRICAL' or type_hint == 'CYLINDER':
            return SurfaceFitter.fit_cylinder(pts)
        elif type_hint == 'SPHERICAL' or type_hint == 'SPHERE':
            return SurfaceFitter.fit_sphere(pts)
        
        # Heuristic fallback if no hint or hint failed (simplified here)
        # Try Plane then Cylinder then Sphere
        plane_res = SurfaceFitter.fit_plane(pts)
        if plane_res.get('rmse', float('inf')) < 0.05:
            return plane_res
            
        cyl_res = SurfaceFitter.fit_cylinder(pts)
        if cyl_res.get('rmse', float('inf')) < 0.05:
            return cyl_res
            
        return {'type': 'FREEFORM', 'message': 'No primitive fit well'}
