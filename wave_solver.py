from math_utilities import *


class TrajectoryPoint:
    def __init__(self, pos: Vec2, time: float):
        self.pos: Vec2 = pos
        self.time: float = time


def get_wave_sent_time(b_trajectory_points: list[TrajectoryPoint],
                       a_pos: Vec2,
                       t2: float,
                       b_offset=Vec2(0, 0)):
    for i in reversed(range(1, len(b_trajectory_points))):
        dt = (b_trajectory_points[i].time - b_trajectory_points[i-1].time)
        if dt != 0:
            b_v = (b_trajectory_points[i].pos - b_trajectory_points[i-1].pos) / dt
        else:
            b_v = Vec2(0, 0)

        t1 = get_wave_sent_time_single(b_trajectory_points[i], b_v, a_pos, t2, b_offset)
        if b_trajectory_points[i-1].time <= t1 <= b_trajectory_points[i].time:
            return t1
    return None


def get_wave_sent_time_single(b_trajectory_point: TrajectoryPoint, b_velocity, a_pos, t2, b_offset=Vec2(0, 0)):
    b_t0 = b_trajectory_point.pos + b_offset
    t0 = b_trajectory_point.time

    t1 = t2 - norm(b_t0 + b_velocity * (t2 - t0) - a_pos)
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
