from math_utilities import *
import numpy as np


class TrajectoryPoint:
    def __init__(self, pos: Vec2, time: float):
        self.pos: Vec2 = pos
        self.time: float = time


def get_wave_sent_time_and_i(b_trajectory_points: list[TrajectoryPoint],
                             a_pos: Vec2,
                             t2: float,
                             b_offset=Vec2(0, 0),
                             light_speed=1):
    for i in reversed(range(1, len(b_trajectory_points))):
        dt = (b_trajectory_points[i].time - b_trajectory_points[i - 1].time)
        if dt != 0:
            b_v = (b_trajectory_points[i].pos - b_trajectory_points[i - 1].pos) / dt
        else:
            b_v = Vec2(0, 0)

        t1 = get_wave_sent_time_single(b_trajectory_points[i], b_v, a_pos, t2, b_offset, light_speed)
        if b_trajectory_points[i - 1].time <= t1 <= b_trajectory_points[i].time:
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
        if trajectory_points[i].time <= t <= trajectory_points[i + 1].time:
            t = (trajectory_points[i + 1].time - t) / (trajectory_points[i + 1].time - trajectory_points[i].time)
            velocity = (trajectory_points[i + 1].pos - trajectory_points[i].pos)
            return trajectory_points[i + 1].pos - velocity * t
    return None


def find_transformation(X, Y):
    """ Returns the rotation (angle1), the scaling in x (sx), and the scaling in y (sy), and the rotation2 (angle2)
    Such that, A = R(angle1)S(sx, sy)R(angle2)
    and for all i, A x_i = y_i
    X has a shape (N, 2), and Y has a shape (N, 2)
    """
    A = (np.linalg.inv(X.T @ X) @ X.T @ Y).T
    U, S, V_t = np.linalg.svd(A)
    angle1 = np.atan2(U[1, 0], U[0, 0])
    angle2 = np.atan2(V_t[1, 0], V_t[0, 0])
    return angle1, S[0], S[1], angle2


def find_deformation(X, light_speed, time, center, trajectory):
    X.insert(0, Vec2(0, 0))
    Y = find_points(X, light_speed, time, center, trajectory)
    if Y is None: return
    c = Y[0]
    for i in reversed(range(len(X))):
        X[i] = X[i].get()
        Y[i] = (Y[i] - Y[0]).get()
    return c, *find_transformation(np.array(X), np.array(Y))


def find_points(offsets, light_speed, time, center, trajectory):
    time_and_i = get_wave_sent_time_and_i(trajectory, center, time, light_speed=light_speed)
    if time_and_i is None:
        return
    t, i = time_and_i
    t1 = trajectory[i - 1]
    t2 = trajectory[i]
    v = (t2.pos - t1.pos) / (t2.time - t1.time)

    p = []
    for x in offsets:
        traj = TrajectoryPoint(t2.pos + x, t2.time)
        t_x = get_wave_sent_time_single(traj, v, center, time, light_speed=light_speed)
        p.append(t2.pos + x + v * (t_x - t2.time))
    return p


def simplify_trajectory(trajectory: list[TrajectoryPoint], current_time, threshold=lambda t: 0.1) -> None:
    """ Simplifies the trajectory in-place (using pop function)
    threshold : a function that says the threshold we can take for a certain amount of time.
    We can, for example, say that if something is ancient, we don't need something as precise as if it is recent.
    """
    for i in reversed(range(1, len(trajectory) - 1)):
        original_p = trajectory[i].pos
        v = (trajectory[i + 1].pos - trajectory[i - 1].pos) / (trajectory[i + 1].time - trajectory[i - 1].time)
        relative_t = current_time - trajectory[i].time

        #   dt1   dt2
        # |-----|-----|
        dt1 = trajectory[i].time - trajectory[i - 1].time
        dt2 = trajectory[i + 1].time - trajectory[i].time

        reconstructed_p1 = trajectory[i - 1].pos + v * dt1
        reconstructed_p2 = trajectory[i + 1].pos - v * dt2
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
