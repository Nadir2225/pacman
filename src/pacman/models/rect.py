class Rect:
    def __init__(
        self,
        left: float,
        top: float,
        width: float,
        height: float,
    ):
        self.left = left
        self.top = top
        self.width = width
        self.height = height

    @property
    def center(self):
        return (
            self.left + self.width / 2,
            self.top + self.height / 2
        )

    @center.setter
    def center(self, value):
        self.left = value[0] - self.width / 2
        self.top = value[1] - self.height / 2

    def colliderect(self, object: "Rect") -> bool:
        return (
            self.left < object.left + object.width and
            self.left + self.width > object.left and
            self.top < object.top + object.height and
            self.top + self.height > object.top
        )

    def get(self):
        return (self.left, self.top, self.width, self.height)
