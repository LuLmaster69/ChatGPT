"""Small map toolkit: Natural Earth GeoJSON rings, projections, sphere rotation, areas.

All angles in degrees on input; projections return unitless coordinates
(radians-scale) that the film maps to pixels with its own view.
"""
import json, math
import numpy as np

R_EARTH = 6371.0088  # km, mean radius


def load(path):
    """-> {name: {"props": {...}, "rings": [np.array([[lon, lat], ...]), ...]}} (outer rings only)."""
    d = json.load(open(path))
    out = {}
    for f in d["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [np.array(p[0], float) for p in polys]
        out[f["properties"]["NAME"]] = {"props": f["properties"], "rings": rings}
    return out


def densify(ring, step=1.0):
    """Insert points so no segment is longer than `step` degrees (smooth curves when projected)."""
    pts = [ring[0]]
    for a, b in zip(ring[:-1], ring[1:]):
        n = max(1, int(math.ceil(np.abs(b - a).max() / step)))
        for j in range(1, n + 1):
            pts.append(a + (b - a) * j / n)
    return np.array(pts)


def mercator(ll, max_lat=85.0):
    lon, lat = np.radians(ll[:, 0]), np.radians(np.clip(ll[:, 1], -max_lat, max_lat))
    return np.stack([lon, np.log(np.tan(math.pi / 4 + lat / 2))], 1)


def equirect(ll):
    return np.radians(ll)


def ortho(ll, lon0=0.0, lat0=0.0):
    """Orthographic; also returns visibility mask."""
    lon, lat = np.radians(ll[:, 0] - lon0), np.radians(ll[:, 1])
    p0 = math.radians(lat0)
    x = np.cos(lat) * np.sin(lon)
    y = math.cos(p0) * np.sin(lat) - math.sin(p0) * np.cos(lat) * np.cos(lon)
    vis = math.sin(p0) * np.sin(lat) + math.cos(p0) * np.cos(lat) * np.cos(lon) >= 0
    return np.stack([x, y], 1), vis


A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796


def equal_earth(ll):
    lon, lat = np.radians(ll[:, 0]), np.radians(ll[:, 1])
    th = np.arcsin(math.sqrt(3) / 2 * np.sin(lat))
    th2 = th * th
    th6 = th2 ** 3
    x = 2 * math.sqrt(3) * lon * np.cos(th) / (3 * (9 * A4 * th6 * th2 + 7 * A3 * th6 + 3 * A2 * th2 + A1))
    y = th * (A4 * th6 * th2 + A3 * th6 + A2 * th2 + A1)
    return np.stack([x, y], 1)


def to_xyz(ll):
    lon, lat = np.radians(ll[:, 0]), np.radians(ll[:, 1])
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], 1)


def to_ll(xyz):
    return np.stack([np.degrees(np.arctan2(xyz[:, 1], xyz[:, 0])), np.degrees(np.arcsin(np.clip(xyz[:, 2], -1, 1)))], 1)


def move(ll, src, dst, frac=1.0):
    """Rigidly rotate points on the sphere so `src` (lon, lat) goes toward `dst` (frac 0..1 of the way).
    Shapes and true areas are kept: this is the 'true size' drag."""
    a = to_xyz(np.array([src], float))[0]
    b = to_xyz(np.array([dst], float))[0]
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    if s < 1e-12:
        return ll.copy()
    ax /= s
    ang = math.atan2(s, float(np.dot(a, b))) * frac
    v = to_xyz(ll)
    c, sn = math.cos(ang), math.sin(ang)
    v2 = v * c + np.cross(ax, v) * sn + np.outer(v @ ax, ax) * (1 - c)  # Rodrigues
    return to_ll(v2)


def sphere_area(ring):
    """Area of a lon/lat ring on the sphere, km^2 (works for rings not crossing the dateline)."""
    lon, lat = np.radians(ring[:, 0]), np.radians(ring[:, 1])
    s = np.sum((lon[1:] - lon[:-1]) * (2 + np.sin(lat[:-1]) + np.sin(lat[1:])))
    return abs(s) * R_EARTH ** 2 / 2


def plane_area(xy):
    x, y = xy[:, 0], xy[:, 1]
    return abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2


def circle(lon, lat, r_deg, n=48):
    """Small circle of angular radius r_deg on the sphere (Tissot indicatrix)."""
    c = to_xyz(np.array([[lon, lat]], float))[0]
    up = np.array([0, 0, 1.0]) if abs(lat) < 89 else np.array([1.0, 0, 0])
    e1 = np.cross(up, c); e1 /= np.linalg.norm(e1)
    e2 = np.cross(c, e1)
    r = math.radians(r_deg)
    th = np.linspace(0, 2 * math.pi, n)
    v = np.outer(np.cos(r) * np.ones(n), c) + np.sin(r) * (np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2))
    return to_ll(v)
