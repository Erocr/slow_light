from GameObject import GameObject, Player


class Model:
    def __init__(self):
        self.gameObjects = []
        self.player = None
        self.time = 0
        self.inputHandler = None
        self.initialize()

    def initialize(self):
        self.player = Player(self)
        self.add_gameobject(self.player)

    def add_gameobject(self, gameobject: GameObject):
        self.gameObjects.append(gameobject)

    def update(self):
        self.time += 1
        for gameObject in self.gameObjects:
            gameObject.update(self.inputHandler)


