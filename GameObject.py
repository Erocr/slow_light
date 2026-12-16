from wave_solver import TrajectoryPoint, simplify_trajectory
import pygame as pg
from math_utilities import Vec2
from InputManager import InputHandler
from math import log


class GameObject:
    def __init__(self, model):
        self.trajectory: list[TrajectoryPoint] = []
        self.image: pg.Surface | None = None
        self.debug_image: pg.Surface | None = None
        self.size = Vec2(0, 0)
        self.model = model

    def update(self, inputHandler):
        simplify_trajectory(self.trajectory, self.model.time, threshold=lambda t: 0 if t <= 0 else log(1 + 0.01 * t))


class Player(GameObject):
    def __init__(self, model):
        super().__init__(model)
        self.size = Vec2(5, 5)
        self.debug_image = pg.Surface(self.size.get())
        self.debug_image.fill((0, 0, 0, 0))
        pg.draw.circle(self.debug_image, (255, 255, 255), (self.size/2).get(), self.size.x//2)
        self.trajectory.append(TrajectoryPoint(Vec2(0, 0), model.time))

    def update(self, inputHandler: InputHandler):
        super().update(inputHandler)
        next_pos = self.trajectory[-1].pos
        speed = 1
        if inputHandler.holding(pg.K_RIGHT):
            next_pos += Vec2(1, 0) * speed
        if inputHandler.holding(pg.K_LEFT):
            next_pos += Vec2(-1, 0) * speed
        if inputHandler.holding(pg.K_UP):
            next_pos += Vec2(0, -1) * speed
        if inputHandler.holding(pg.K_DOWN):
            next_pos += Vec2(0, 1) * speed

        self.trajectory.append(TrajectoryPoint(next_pos, self.model.time))


class MovingObject(GameObject):
    def __init__(self, model, init_pos: TrajectoryPoint, final_pos: TrajectoryPoint):
        super().__init__(model)
        self.trajectory: list[TrajectoryPoint] = [init_pos, final_pos]
        self.dt = final_pos.time - init_pos.time
        self.v = final_pos.pos - init_pos.pos
        self.size = Vec2(30, 30)
        # self.image = pg.Surface(self.size.get()).convert_alpha()
        # self.image.fill((255, 255, 255, 255))
        self.image = pg.image.load("assets/test.png").convert_alpha()
        # self.debug_image = pg.Surface(self.size.get())
        # self.debug_image.fill((255, 0, 255))
        self.debug_image = pg.image.load("assets/debug_test.png").convert_alpha()

    def update(self, inputHandler):
        super().update(inputHandler)
        if self.model.time > self.trajectory[-1].time:
            t = self.trajectory[-1].time
            self.trajectory.append(TrajectoryPoint(self.trajectory[0].pos, t + self.dt))
            self.trajectory.append(TrajectoryPoint(self.trajectory[1].pos, t + 2 * self.dt))


