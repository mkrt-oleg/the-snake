from random import choice

import pygame as pg

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_POSITIONS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for y in range(GRID_HEIGHT) for x in range(GRID_WIDTH)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 5

screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка (чтобы выйти из игры жми Esc)')
clock = pg.time.Clock()


class GameObject:
    """Общие координаты и цвет игрового объекта."""

    def __init__(self):
        """Поместить объект в центр поля."""
        self.position = SCREEN_CENTER
        self.body_color = None

    def draw(self):
        """Отрисовать объект в дочернем классе."""
        raise NotImplementedError

    @staticmethod
    def draw_cell(position, color):
        """Нарисовать клетку с границей на игровой поверхности."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, занимающее свободную клетку игрового поля."""

    def __init__(self, occupied=()):
        """Создать яблоко на свободной клетке."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбрать свободную клетку; вернуть False, если поле заполнено."""
        available = ALL_POSITIONS - set(occupied)
        if not available:
            return False
        self.position = choice(tuple(available))
        return True

    def draw(self):
        """Нарисовать яблоко."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """Змейка: её сегменты, направление, движение."""

    def __init__(self):
        """Создать змейку длиной в одну клетку, направленную вправо."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset(direction=RIGHT)

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Применить подготовленный поворот и очистить."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def next_head_position(self):
        """Вычислить следующую позицию при переходе через границу."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        return ((x + dx * GRID_SIZE) % SCREEN_WIDTH,
                (y + dy * GRID_SIZE) % SCREEN_HEIGHT)

    def move(self):
        """Переместить голову и удалить хвост, если роста нет."""
        self.positions.insert(0, self.next_head_position())
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Стереть прежний хвост и нарисовать все сегменты."""
        if self.last is not None:
            pg.draw.rect(
                screen, BOARD_BACKGROUND_COLOR,
                pg.Rect(self.last, (GRID_SIZE, GRID_SIZE)),
            )
        for position in self.positions[1:]:
            self.draw_cell(position, self.body_color)
        self.draw_cell(self.get_head_position(), self.body_color)

    def reset(self, direction=None):
        """Вернуть змейку в центр и задать направление движения."""
        self.length = 1
        self.position = SCREEN_CENTER
        self.positions = [self.position]
        self.direction = (
            direction if direction is not None else choice(DIRECTIONS)
        )
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обработать закрытие окна и не более одного поворота за шаг."""
    keys = {
        pg.K_UP: UP,
        pg.K_DOWN: DOWN,
        pg.K_LEFT: LEFT,
        pg.K_RIGHT: RIGHT,
    }
    for event in pg.event.get():
        if (event.type == pg.QUIT
                or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE)):
            pg.quit()
            raise SystemExit
        if event.type == pg.KEYDOWN and game_object.next_direction is None:
            direction = keys.get(event.key)
            opposite = tuple(-value for value in game_object.direction)
            if direction and direction != opposite:
                if direction != game_object.direction:
                    game_object.next_direction = direction


def reset_game(snake, apple):
    """Начать новую игру, очистить поле и разместить яблоко."""
    snake.reset()
    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.randomize_position(snake.positions)


def main():
    """Создать объекты и выполнять игровой цикл до закрытия окна."""
    pg.init()
    snake = Snake()
    apple = Apple(snake.positions)
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        eating = snake.next_head_position() == apple.position
        if eating:
            snake.length += 1
        snake.move()

        if snake.get_head_position() in snake.positions[4:]:
            reset_game(snake, apple)
        elif eating and not apple.randomize_position(snake.positions):
            # Все клетки заняты: начать новую игру без бесконечного поиска.
            reset_game(snake, apple)

        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
