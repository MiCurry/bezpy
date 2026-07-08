from typing import List, Tuple, Dict
from shapely.geometry import Polygon 

class Region:
    def __init__(self, name : str,
                 lower_lat : float, upper_lat : float,
                 left_lon : float, right_lon : float):
        self.name : str = name
        self.llat : float = float(lower_lat)
        self.ulat : float = float(upper_lat)
        self.llon : float = float(left_lon)
        self.rlon : float = float(right_lon)
        self.bounds = [self.llat, self.ulat, self.llon, self.rlon]
        self.lat_bounds : Tuple(float) = (self.llat, self.ulat)
        self.lon_bounds : Tuple(float) = (self.llon, self.rlon)
        self.shape : Polygon = Polygon([(self.llon, self.llat),
                                        (self.rlon, self.llat),
                                        (self.rlon, self.ulat),
                                        (self.llon, self.ulat)])

    def __str__(self) -> str:
        return f"<Region - '{self.name}' - Lats: {self.llat:.1f} - {self.ulat:.1f} Lons: {self.llon:.1f} - {self.rlon:.1f}>"

    def point_inside(self, lat : float, lon : float) -> bool:
        if (lat >= self.llat and lat <= self.ulat) and (lon >= self.llon and lon <= self.rlon):
            return True