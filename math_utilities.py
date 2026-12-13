from math import sqrt


class Vec2:
    def __init__(self, x: float, y: float):
        self.x: float = x
        self.y: float = y

    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)

    def __neg__(self):
        return Vec2(-self.x, -self.y)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if isinstance(other, Vec2):
            return Vec2(self.x * other.x, self.y * other.y)
        else:
            return Vec2(self.x * other, self.y * other)

    def __truediv__(self, other):
        if isinstance(other, Vec2):
            return Vec2(self.x / other.x, self.y / other.y)
        else:
            return Vec2(self.x / other, self.y / other)

    def __str__(self):
        return f"<{self.x}, {self.y}>"

    def get(self) -> tuple[float, float]:
        return self.x, self.y


def scalar(v1: Vec2, v2: Vec2):
    return v1.x * v2.x + v1.y * v2.y


def dist_squared(v1: Vec2, v2: Vec2):
    s = v1 - v2
    return scalar(s, s)


def dist(v1: Vec2, v2: Vec2):
    s = v1 - v2
    return sqrt(scalar(s, s))


def norm_squared(v: Vec2):
    return scalar(v, v)


def norm(v: Vec2):
    return sqrt(norm_squared(v))


def solve_square_equation(a, b, c) -> tuple[int, int] | None:
    """
    Solve a polynomial equation of degree 2 :
    ax^2 + bx + c = 0

    Returns None if there are no results in R
    """
    discr = b * b - 4 * a * c
    if discr < 0:
        return
    frac = 0.5 / a
    sqrt_discr = sqrt(discr)
    return (- b - sqrt_discr) * frac, (- b + sqrt_discr) * frac


if __name__ == "__main__":
    x1, x2 = solve_square_equation(1, 3, -5)
