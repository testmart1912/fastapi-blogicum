from geoalchemy2.elements import WKTElement


def build_point(latitude: float, longitude: float) -> WKTElement:
    """Build a PostGIS point for the location coordinates.

    Note: WKT uses X Y order, so longitude goes first.
    """
    return WKTElement(f'POINT({longitude} {latitude})', srid=4326)