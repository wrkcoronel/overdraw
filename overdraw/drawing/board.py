class Board:
    """As formas desenhadas no canvas, com as opções que recriam cada uma."""

    TAG = "obj"

    def __init__(self, canvas):
        self._canvas = canvas
        self._shapes = {}
        self._creators = {
            "line": canvas.create_line,
            "rect": canvas.create_rectangle,
            "oval": canvas.create_oval,
            "poly": canvas.create_polygon,
            "text": canvas.create_text,
            "blur": canvas.create_image,
        }

    def add(self, kind, points, **options):
        item = self._creators[kind](*points, **options, tags=self.TAG)
        self._shapes[item] = (kind, options)
        return item

    def remove(self, item):
        self._canvas.delete(item)
        self._shapes.pop(item, None)

    def replace(self, item, kind, points, **options):
        """Troca a forma por outra, na mesma camada."""
        new = self.add(kind, points, **options)
        self._canvas.tag_raise(new, item)
        self.remove(item)
        return new

    def exists(self, item):
        return bool(item and self._canvas.type(item))

    def kind(self, item):
        return self._shapes[item][0]

    def options(self, item):
        return dict(self._shapes[item][1])

    def configure(self, item, **changes):
        self._shapes[item][1].update(changes)
        self._canvas.itemconfigure(item, **changes)

    def points(self, item):
        return list(self._canvas.coords(item))

    def place(self, item, points):
        self._canvas.coords(item, *points)

    def move(self, item, dx, dy):
        self._canvas.move(item, dx, dy)

    def box(self, item):
        return self._canvas.bbox(item)

    def near(self, x, y, radius):
        found = self._canvas.find_overlapping(x - radius, y - radius, x + radius, y + radius)
        return [item for item in found if self.TAG in self._canvas.gettags(item)]

    def snapshot(self):
        items = self._canvas.find_withtag(self.TAG)
        return [(self.kind(item), self.points(item), self.options(item)) for item in items]

    def restore(self, snapshot):
        self._canvas.delete(self.TAG)
        self._shapes.clear()
        for kind, points, options in snapshot:
            self.add(kind, points, **options)
