import pygame as pg
from wave_solver import get_wave_sent_time, position, find_points, find_deformation
from math_utilities import Vec2
from math import cos, sin, pi


class View:
    def __init__(self, model):
        self.SCREEN_SIZE = Vec2(800, 500)
        self.screen = pg.display.set_mode(self.SCREEN_SIZE.get(), pg.RESIZABLE)
        self.center = Vec2(0, 0)
        self.model = model
        self.time_debug_wave = -1
        self.light_speed = 5

    def draw_game_object(self, gameObject):
        if gameObject.image is not None:
            self.draw_deformated(gameObject)
            """
            t = get_wave_sent_time(gameObject.trajectory, self.center, self.model.time, light_speed=self.light_speed)
            p = position(gameObject.trajectory, t)
            if p is not None:
                self.screen.blit(gameObject.image, (p - self.center - gameObject.size/2 + self.SCREEN_SIZE/2).get())
            """
        if gameObject.debug_image is not None:
            p = position(gameObject.trajectory, self.model.time)
            if p is not None:
                self.screen.blit(gameObject.debug_image, (p - self.center - gameObject.size / 2 + self.SCREEN_SIZE / 2).get())

    def draw_deformated(self, gameObject):
        offsets = [
            -gameObject.size/2,
            Vec2(gameObject.size.x, -gameObject.size.y)/2,
            Vec2(-gameObject.size.x, gameObject.size.y)/2,
            gameObject.size/2
        ]
        result = find_deformation(offsets, self.light_speed, self.model.time, self.center,
                                                          gameObject.trajectory)
        if result is None: return
        center, angle1, sx, sy, angle2 = result
        image = pg.transform.rotate(gameObject.image, angle2 * 180 / pi)
        image = pg.transform.scale_by(image, (sx, sy))
        image = pg.transform.rotate(image, -angle1 * 180 / pi)
        self.screen.blit(image, (center - self.center - Vec2(*image.get_size()) / 2 + self.SCREEN_SIZE / 2).get())

    def draw_debug_points(self, gameObject):
        size = gameObject.size
        trajectory = gameObject.trajectory
        x1 = -size / 2
        x2 = Vec2(size.x, -size.y) / 2
        x3 = Vec2(-size.x, size.y) / 2
        x4 = size / 2
        x = [x1, x2, x3, x4]
        N = 0
        for theta in range(N):
            theta = theta * 2 * pi / N
            x.append(Vec2(size.x * cos(theta) - size.y * sin(theta), size.x * sin(theta) + size.y * cos(theta)) * 0.5)

        #  p1 ------- p2
        #  |  center  |
        #  p3 ------- p4
        p = find_points(x, self.light_speed, self.model.time, self.center, trajectory)
        if p is None:
            return
        for point in p:
            pg.draw.circle(self.screen, (255, 0, 0), (point - self.center + self.SCREEN_SIZE/2).get(), 3)

    def draw_debug_wave(self, gameObject, t=0):
        traj = gameObject.trajectory
        for i in range(1, len(traj)):
            if traj[i].time > t:
                radius = self.model.time - t
                dt = (self.model.time - traj[i-1].time)
                v = (traj[i].pos - traj[i-1].pos) / (traj[i].time - traj[i-1].time)
                p = traj[i-1].pos + v * dt
                pg.draw.circle(self.screen, (255, 0, 0), (p + self.SCREEN_SIZE / 2).get(),
                               radius*self.light_speed, 1)
                break
    def draw_debug_center(self):
        pg.draw.circle(self.screen, (255, 255, 255), (self.SCREEN_SIZE/2).get(), 3)

    def init_update(self):
        self.center = self.model.player.trajectory[-1].pos

    def update(self):
        self.init_update()

        self.screen.fill((0, 0, 0))
        for gameObject in self.model.gameObjects:
            self.draw_game_object(gameObject)
        self.draw_debug_points(self.model.gameObjects[1])
        if self.model.inputHandler.holding(pg.K_SPACE):
            self.time_debug_wave = self.model.time
        if self.time_debug_wave >= 0:
            for gameObject in self.model.gameObjects[1:]:
                self.draw_debug_wave(gameObject, self.time_debug_wave)
        self.draw_debug_center()
        pg.display.flip()
