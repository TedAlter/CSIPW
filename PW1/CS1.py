from math import sqrt, sin, cos, atan2, acos, isclose, pi
import random
import time


class CartesianPoint2D:
    def __init__(self, x, y):
        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)

    def __setattr__(self, name, value):
        raise AttributeError("CartesianPoint2D is immutable")

    @staticmethod
    def fromPolar(p):
        x = p.radius * cos(p.angle)
        y = p.radius * sin(p.angle)

        return CartesianPoint2D(x, y)


class PolarPoint:
    def __init__(self, radius, angle):
        object.__setattr__(self, "radius", radius)
        object.__setattr__(self, "angle", angle)

    def __setattr__(self, name, value):
        raise AttributeError("PolarPoint is immutable")

    @staticmethod
    def fromCartesian(p):
        radius = sqrt(p.x ** 2 + p.y ** 2)
        angle = atan2(p.y, p.x)

        return PolarPoint(radius, angle)


class CartesianPoint3D:
    def __init__(self, x, y, z):
        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)
        object.__setattr__(self, "z", z)

    def __setattr__(self, name, value):
        raise AttributeError("CartesianPoint3D is immutable")

    @staticmethod
    def fromSpherical(p):
        x = p.radius * sin(p.polarAngle) * cos(p.azimuth)
        y = p.radius * sin(p.polarAngle) * sin(p.azimuth)
        z = p.radius * cos(p.polarAngle)

        return CartesianPoint3D(x, y, z)


class SphericalPoint:
    def __init__(self, radius, azimuth, polarAngle):
        object.__setattr__(self, "radius", radius)
        object.__setattr__(self, "azimuth", azimuth)
        object.__setattr__(self, "polarAngle", polarAngle)

    def __setattr__(self, name, value):
        raise AttributeError("SphericalPoint is immutable")

    @staticmethod
    def fromCartesian(p):
        radius = sqrt(p.x ** 2 + p.y ** 2 + p.z ** 2)

        azimuth = atan2(p.y, p.x)
        polarAngle = acos(p.z / radius)

        return SphericalPoint(radius, azimuth, polarAngle)


def distanceCartesian2D(p1, p2):
    return sqrt(
        (p2.x - p1.x) ** 2 +
        (p2.y - p1.y) ** 2
    )


def distancePolar(p1, p2):
    return sqrt(
        p1.radius ** 2 +
        p2.radius ** 2 -
        2 * p1.radius * p2.radius *
        cos(p1.angle - p2.angle)
    )


def distanceSpherical(p1, p2):
    cosAngle = (
        sin(p1.polarAngle) *
        sin(p2.polarAngle) *
        cos(p1.azimuth - p2.azimuth)
        +
        cos(p1.polarAngle) *
        cos(p2.polarAngle)
    )

    return sqrt(
        p1.radius ** 2 +
        p2.radius ** 2 -
        2 * p1.radius * p2.radius * cosAngle
    )

def arcDistanceSpherical(p1, p2):
    if not isclose(p1.radius, p2.radius):
        raise ValueError("Точки должны находиться на одной сфере")

    angle = acos(
        sin(p1.polarAngle) *
        sin(p2.polarAngle) *
        cos(p1.azimuth - p2.azimuth)
        +
        cos(p1.polarAngle) *
        cos(p2.polarAngle)
    )

    return p1.radius * angle

if __name__ == '__main__':

    N = 100000

    # =========================================================
    # 3.1. БЕНЧМАРК 2D
    # =========================================================

    polar_pairs_2d = []
    cartesian_pairs_2d = []


    for _ in range(N):
        p1 = PolarPoint(
            random.uniform(0, 100),
            random.uniform(0, 2 * pi)
        )

        p2 = PolarPoint(
            random.uniform(0, 100),
            random.uniform(0, 2 * pi)
        )

        polar_pairs_2d.append((p1, p2))

        # Предварительное преобразование в CartesianPoint2D
        c1 = CartesianPoint2D.fromPolar(p1)
        c2 = CartesianPoint2D.fromPolar(p2)

        cartesian_pairs_2d.append((c1, c2))


    # 2D — Polar

    start = time.perf_counter()

    for p1, p2 in polar_pairs_2d:
        distancePolar(p1, p2)

    polar_2d_time = time.perf_counter() - start


    # 2D — Cartesian

    start = time.perf_counter()

    for p1, p2 in cartesian_pairs_2d:
        distanceCartesian2D(p1, p2)

    cartesian_2d_time = time.perf_counter() - start


    print("\n===== БЕНЧМАРК 2D =====")
    print(f"Кількість пар: {N}")
    print(f"Polar:     {polar_2d_time:.6f} с")
    print(f"Cartesian: {cartesian_2d_time:.6f} с")


    # =========================================================
    # 3.2. БЕНЧМАРК 3D
    # =========================================================

    spherical_pairs_3d = []
    cartesian_pairs_3d = []

    # Генерация пар точек
    # Радиус внутри одной пары одинаковый
    for _ in range(N):

        radius = random.uniform(1, 100)

        p1 = SphericalPoint(
            radius,
            random.uniform(0, 2 * pi),
            random.uniform(0, pi)
        )

        p2 = SphericalPoint(
            radius,
            random.uniform(0, 2 * pi),
            random.uniform(0, pi)
        )

        spherical_pairs_3d.append((p1, p2))

        # Предварительное преобразование в CartesianPoint3D
        c1 = CartesianPoint3D.fromSpherical(p1)
        c2 = CartesianPoint3D.fromSpherical(p2)

        cartesian_pairs_3d.append((c1, c2))


    # хорда

    start = time.perf_counter()

    for p1, p2 in spherical_pairs_3d:
        distanceSpherical(p1, p2)

    spherical_chord_time = time.perf_counter() - start


    # дуга

    start = time.perf_counter()

    for p1, p2 in spherical_pairs_3d:
        arcDistanceSpherical(p1, p2)

    spherical_arc_time = time.perf_counter() - start


    # Cartesian

    start = time.perf_counter()

    for p1, p2 in cartesian_pairs_3d:
        distance = sqrt(
            (p2.x - p1.x) ** 2 +
            (p2.y - p1.y) ** 2 +
            (p2.z - p1.z) ** 2
        )

    cartesian_3d_time = time.perf_counter() - start


    print("\n===== БЕНЧМАРК 3D =====")
    print(f"Кількість пар: {N}")
    print(f"Сферичні (хорда):  {spherical_chord_time:.6f} с")
    print(f"Сферичні (дуга):   {spherical_arc_time:.6f} с")
    print(f"Cartesian:         {cartesian_3d_time:.6f} с")

#===================================================
#ПЕРЕВІРКА КОРРЕКТНОСТІ
#==================================================

    print("\n===== ПЕРЕВІРКА КОНВЕРТАЦІЇ 2D =====")

    for i, (p1, _) in enumerate(polar_pairs_2d[:3], 1):
        print(f"Тест {i}")

        cartesian = CartesianPoint2D.fromPolar(p1)
        result = PolarPoint.fromCartesian(cartesian)

        print(
            f"Початкова PolarPoint: "
            f"radius={p1.radius:.6f}, angle={p1.angle:.6f}"
        )

        print(
            f"CartesianPoint2D: "
            f"x={cartesian.x:.6f}, y={cartesian.y:.6f}"
        )

        print(
            f"Отримана PolarPoint: "
            f"radius={result.radius:.6f}, angle={result.angle:.6f}"
        )

    print("\n===== ПЕРЕВІРКА КОНВЕРТАЦІЇ 3D =====")

    for i, (p1, _) in enumerate(spherical_pairs_3d[:3], 1):
        print(f"Тест {i}")

        cartesian = CartesianPoint3D.fromSpherical(p1)
        result = SphericalPoint.fromCartesian(cartesian)

        print(
            f"Початкова SphericalPoint: "
            f"radius={p1.radius:.6f}, "
            f"azimuth={p1.azimuth:.6f}, "
            f"polarAngle={p1.polarAngle:.6f}"
        )

        print(
            f"CartesianPoint3D: "
            f"x={cartesian.x:.6f}, "
            f"y={cartesian.y:.6f}, "
            f"z={cartesian.z:.6f}"
        )

        print(
            f"Отримана SphericalPoint: "
            f"radius={result.radius:.6f}, "
            f"azimuth={result.azimuth:.6f}, "
            f"polarAngle={result.polarAngle:.6f}"
        )