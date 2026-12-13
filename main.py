from View import View
from InputManager import InputHandler
from Model import Model
from GameObject import MovingObject
from wave_solver import TrajectoryPoint
from math_utilities import Vec2
import time


model = Model()
view = View(model)
inputHandler = InputHandler()
model.inputHandler = inputHandler

bus = MovingObject(model, TrajectoryPoint(Vec2(-200, -100), 0), TrajectoryPoint(Vec2(200, -100), 500))
model.add_gameobject(bus)

while not inputHandler.quit:
    model.update()
    view.update()
    inputHandler.update()
    time.sleep(0.01)
