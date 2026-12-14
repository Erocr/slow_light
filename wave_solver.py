from math_utilities import *
from pygame import Surface, transform


class TrajectoryPoint:
    def __init__(self, pos: Vec2, time: float):
        self.pos: Vec2 = pos
        self.time: float = time


def deformation(trajectory: list[TrajectoryPoint], a_pos, t2, light_speed, size: Vec2, image: Surface):
    x1 = -size / 2
    x2 = Vec2(size.x, -size.y) / 2
    x3 = Vec2(-size.x, size.y) / 2
    x4 = size / 2
    #  p1 ------- p2
    #  |  center  |
    #  p3 ------- p4
    center = get_wave_sent_time(trajectory, a_pos, t2, light_speed=light_speed)
    p1 = get_wave_sent_time(trajectory, a_pos, t2, light_speed=light_speed, b_offset=x1)
    p2 = get_wave_sent_time(trajectory, a_pos, t2, light_speed=light_speed, b_offset=x2)
    p3 = get_wave_sent_time(trajectory, a_pos, t2, light_speed=light_speed, b_offset=x3)
    p4 = get_wave_sent_time(trajectory, a_pos, t2, light_speed=light_speed, b_offset=x4)
    y1 = p1 - center
    y2 = p2 - center
    y3 = p3 - center
    y4 = p4 - center

    # A is the transformation matrix
    # A x1 = y1 ; A x2 = y2 ; A x3 = y3 ; A x4 = y4
    # But potentially, y1, y2, y3, and y4 don't come from the same linear movement
    # So, maybe A doesn't exist.
    # This is why we search the optimal A


def get_wave_sent_time_and_i(b_trajectory_points: list[TrajectoryPoint],
                           a_pos: Vec2,
                           t2: float,
                           b_offset=Vec2(0, 0),
                           light_speed=1):
    for i in reversed(range(1, len(b_trajectory_points))):
        dt = (b_trajectory_points[i].time - b_trajectory_points[i-1].time)
        if dt != 0:
            b_v = (b_trajectory_points[i].pos - b_trajectory_points[i-1].pos) / dt
        else:
            b_v = Vec2(0, 0)

        t1 = get_wave_sent_time_single(b_trajectory_points[i], b_v, a_pos, t2, b_offset, light_speed)
        if b_trajectory_points[i-1].time <= t1 <= b_trajectory_points[i].time:
            return t1, i
    return None


def get_wave_sent_time(b_trajectory_points: list[TrajectoryPoint],
                       a_pos: Vec2,
                       t2: float,
                       b_offset=Vec2(0, 0),
                       light_speed=1):
    res = get_wave_sent_time_and_i(b_trajectory_points, a_pos, t2, b_offset, light_speed)
    if res is not None:
        return res[0]


def get_wave_sent_time_single(b_trajectory_point: TrajectoryPoint, b_velocity, a_pos, t2, b_offset=Vec2(0, 0),
                              light_speed=1):
    b_t0 = b_trajectory_point.pos + b_offset
    t0 = b_trajectory_point.time

    t1 = t2 - norm(b_t0 + b_velocity * (t2 - t0) - a_pos) / light_speed
    return t1


def position(trajectory_points: list[TrajectoryPoint], t):
    if t is None:
        return None
    for i in range(len(trajectory_points) - 1):
        if trajectory_points[i].time <= t <= trajectory_points[i+1].time:
            t = (trajectory_points[i+1].time - t) / (trajectory_points[i+1].time - trajectory_points[i].time)
            velocity = (trajectory_points[i+1].pos - trajectory_points[i].pos)
            return trajectory_points[i+1].pos - velocity * t
    return None


def find_transformation(X, Y):
    """ Returns the rotation (angle), the scaling in x (sx), and the scaling in y (sy)
    Such that, A = R(angle)S(sx, sy)R(-angle)
    and for all i, A x_i = y_i

    It uses approximation approaches
    It could give an inappropriate result
    """
    def derivative(x):
        theta, sx, sy = x
        # I putted the equation in geogebra, where:
        # X is filled with (x, y)
        # Y is filled with (u, v)
        # s := sx ; t := sy ; theta := θ

        # derivative in sx:
        # 2 s x^(2) cos^(4)(θ) + 2 s y ^ (2) sin ^ (4)(θ) + 2 s x ^ (2) cos ^ (2)(θ) sin ^ (2)(θ) + 2s y^(2) cos ^ (2)(θ) sin ^ (2)(θ) - 2u x cos ^ (2)(θ) - 2 v y sin ^ (2)(θ) - 2u y cos(θ) sin(θ) - 2 v x cos(θ) sin(θ) + 4 s x y cos(θ) sin ^ (3)(θ) + 4 s x y cos ^ (3)(θ) sin(θ)

        # derivative in sy:
        # 2t x^(2) sin^(4)(θ) + 2t y^(2) cos^(4)(θ) + 2t x^(2) cos^(2)(θ) sin^(2)(θ) + 2t y^(2) cos^(2)(θ) sin^(2)(θ) - 2u x sin^(2)(θ) - 2v y cos^(2)(θ) + 2u y cos(θ) sin(θ) + 2v x cos(θ) sin(θ) - 4t x y cos(θ) sin^(3)(θ) - 4t x y cos^(3)(θ) sin(θ)

        # derivative in theta:
        # 2s^(2) x y cos^(4)(θ) - 2s^(2) x y sin^(4)(θ) - 2s u y cos^(2)(θ) + 2s u y sin^(2)(θ) - 2s v x cos^(2)(θ) + 2s v x sin^(2)(θ) + 2t u y cos^(2)(θ) + 2t v x cos^(2)(θ) - 2t v x sin^(2)(θ) - 2s^(2) x^(2) cos(θ) sin^(3)(θ) - 2s^(2) x^(2) cos^(3)(θ) sin(θ) + 2s^(2) y^(2) cos(θ) sin^(3)(θ) + 2s^(2) y^(2) cos^(3)(θ) sin(θ) - 2t^(2) x y cos^(4)(θ) + 2t^(2) x y sin^(4)(θ) - 2t


def simplify_trajectory(trajectory: list[TrajectoryPoint], current_time, threshold=lambda t: 0.1) -> None:
    """ Simplifies the trajectory in-place (using pop function)
    threshold : a function that says the threshold we can take for a certain amount of time.
    We can, for example, say that if something is ancient, we don't need something as precise as if it is recent.
    """
    for i in reversed(range(1, len(trajectory) - 1)):
        original_p = trajectory[i].pos
        v = (trajectory[i+1].pos - trajectory[i-1].pos) / (trajectory[i+1].time - trajectory[i-1].time)
        relative_t = current_time - trajectory[i].time

        #   dt1   dt2
        # |-----|-----|
        dt1 = trajectory[i].time - trajectory[i-1].time
        dt2 = trajectory[i+1].time - trajectory[i].time

        reconstructed_p1 = trajectory[i-1].pos + v * dt1
        reconstructed_p2 = trajectory[i+1].pos - v * dt2
        if dist_squared(reconstructed_p1, original_p) <= threshold(relative_t) ** 2 and \
                dist_squared(reconstructed_p2, original_p) <= threshold(relative_t) ** 2:
            trajectory.pop(i)


if __name__ == "__main__":
    trajectory = [
        TrajectoryPoint(Vec2(0, 0), 0),
        TrajectoryPoint(Vec2(5, 0), 10),
        TrajectoryPoint(Vec2(10, 0), 15),
        TrajectoryPoint(Vec2(7.5, 0), 20),
    ]
    a_pos = Vec2(0, 0)
    for t2 in range(25):
        t1 = get_wave_sent_time(trajectory, a_pos, t2)
        print(t2, t1, position(trajectory, t1))
