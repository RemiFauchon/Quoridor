import pygame
import AIPlayer

GRID_SIZE = (9, 9)
SCREEN_SIZE = 600
CELL_SIZE = SCREEN_SIZE // GRID_SIZE[0]

COLORS = {
    'bg': (166, 166, 166),
    'grid': (49, 49, 58),
    'hover': (200, 200, 200),
    'p1': (0, 0, 255),
    'p2': (255, 0, 0),
    'preview': (255, 200, 0),
    'wall': (0, 0, 0)
}


class Game:
    def __init__(self):
        self.GRID_SIZE = GRID_SIZE
        self.SCREEN_SIZE = SCREEN_SIZE
        self.CELL_SIZE = CELL_SIZE

        pygame.init()
        self.ai = AIPlayer.AIPlayer()
        self.screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
        self.reset_game()

    def reset_game(self):
        self.p1_pos = (4, 8)
        self.p2_pos = (4, 0)
        self.turn = 1
        self.running = True
        self.h_walls = []
        self.v_walls = []
        self.preview_wall = None
        self.preview_type = None

    def is_valid_move(self, from_pos, to_pos):
        fx, fy = from_pos
        tx, ty = to_pos

        distance = abs(tx - fx) + abs(ty - fy)
        in_bounds = 0 <= tx < GRID_SIZE[0] and 0 <= ty < GRID_SIZE[1]
        if distance != 1 or not in_bounds:
            return False

        if fx == tx:
            wall_y = min(fy, ty)
            for wx, wy in self.h_walls:
                if wy == wall_y and wx <= fx < wx + 2:
                    return False
        elif fy == ty:
            wall_x = min(fx, tx)
            for wx, wy in self.v_walls:
                if wx == wall_x and wy <= fy < wy + 2:
                    return False

        return True

    def check_win(self, pos, player):
        if player == 1:
            return pos[1] == 0
        return pos[1] == GRID_SIZE[1] - 1

    def place_wall(self, wall_type, pos):
        x, y = pos

        if not (0 <= x <= GRID_SIZE[0] - 2 and 0 <= y <= GRID_SIZE[1] - 2):
            return False

        walls = self.h_walls if wall_type == 'h' else self.v_walls

        for wx, wy in walls:
            if wall_type == 'h' and wy == y and abs(wx - x) < 2:
                return False
            if wall_type == 'v' and wx == x and abs(wy - y) < 2:
                return False

        if pos in walls:
            return False

        walls.append(pos)

        if not self.has_path(self.p1_pos, 0) or not self.has_path(self.p2_pos, GRID_SIZE[1] - 1):
            walls.remove(pos)
            return False

        return True

    def has_path(self, player_pos, goal_row):
        visited = set()
        stack = [player_pos]

        while stack:
            x, y = stack.pop()
            if y == goal_row:
                return True
            if (x, y) in visited:
                continue
            visited.add((x, y))

            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if self.is_valid_move((x, y), (nx, ny)) and (nx, ny) not in visited:
                    stack.append((nx, ny))
        
        return False

    def handle_click(self, mouse_pos, button):
        target = (mouse_pos[0] // CELL_SIZE, mouse_pos[1] // CELL_SIZE)
        
        if button == 1:
            self._handle_move(target)
        elif button == 3:
            self._handle_wall_placement(target)

    def _handle_move(self, target):
        if self.preview_wall is not None:
            self.preview_wall = None
            self.preview_type = None
            return

        current_pos = self.p1_pos if self.turn == 1 else self.p2_pos

        if self.is_valid_move(current_pos, target):
            if self.turn == 1:
                self.p1_pos = target
            else:
                self.p2_pos = target
            
            if self.check_win(target, self.turn):
                self.running = False

            self.turn = 2 if self.turn == 1 else 1

    def _handle_wall_placement(self, pos):
        if self.preview_wall is None:
            self.preview_wall = pos
        else:
            if self.preview_type is not None:
                if self.place_wall(self.preview_type, self.preview_wall):
                    self.turn = 2 if self.turn == 1 else 1
            self.preview_wall = None
            self.preview_type = None

    def update_wall_preview(self, mouse_pos):
        if self.preview_wall is None:
            return
        
        px, py = self.preview_wall
        center_x = (px + 0.5) * CELL_SIZE
        center_y = (py + 0.5) * CELL_SIZE
        dx = mouse_pos[0] - center_x
        dy = mouse_pos[1] - center_y
        
        self.preview_type = 'h' if abs(dx) > abs(dy) else 'v'

    def draw_grid(self, hover_pos):
        for i in range(GRID_SIZE[0]):
            for j in range(GRID_SIZE[1]):
                color = COLORS['hover'] if (j, i) == hover_pos else COLORS['grid']
                rect = pygame.Rect(j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, color, rect, 1)

    def draw_players(self):
        for pos, color in [(self.p1_pos, COLORS['p1']), (self.p2_pos, COLORS['p2'])]:
            pygame.draw.circle(self.screen, color,
                (pos[0] * CELL_SIZE + CELL_SIZE // 2,
                 pos[1] * CELL_SIZE + CELL_SIZE // 2),
                CELL_SIZE // 2.5)

    def draw_walls(self):
        for x, y in self.h_walls:
            pygame.draw.line(self.screen, COLORS['wall'],
                (x * CELL_SIZE, (y + 1) * CELL_SIZE),
                ((x + 2) * CELL_SIZE, (y + 1) * CELL_SIZE), 6)

        for x, y in self.v_walls:
            pygame.draw.line(self.screen, COLORS['wall'],
                ((x + 1) * CELL_SIZE, y * CELL_SIZE),
                ((x + 1) * CELL_SIZE, (y + 2) * CELL_SIZE), 6)

    def draw_preview(self):
        if self.preview_wall is None or self.preview_type is None:
            return
        
        x, y = self.preview_wall
        if self.preview_type == 'h':
            pygame.draw.line(self.screen, COLORS['preview'],
                (x * CELL_SIZE, (y + 1) * CELL_SIZE),
                ((x + 2) * CELL_SIZE, (y + 1) * CELL_SIZE), 6)
        else:
            pygame.draw.line(self.screen, COLORS['preview'],
                ((x + 1) * CELL_SIZE, y * CELL_SIZE),
                ((x + 1) * CELL_SIZE, (y + 2) * CELL_SIZE), 6)

    def apply_ai_move(self):
        if self.turn == 2:
            pygame.time.wait(200)
            move = self.ai.make_move(self)

            if move[0] == 'move':
                self._handle_move(move[1])

            elif move[0] == 'wall':
                if self.place_wall(move[1], move[2]):
                    self.turn = 1

    def render(self):
        self.screen.fill(COLORS['bg'])
        mouse_pos = pygame.mouse.get_pos()
        hover_pos = (mouse_pos[0] // CELL_SIZE, mouse_pos[1] // CELL_SIZE)

        if self.turn == 2:
            self.apply_ai_move()
        
        self.update_wall_preview(mouse_pos)
        self.draw_grid(hover_pos)
        self.draw_walls()
        self.draw_preview()
        self.draw_players()
        pygame.display.flip()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(pygame.mouse.get_pos(), event.button)
            
            self.render()
        
        pygame.quit()


if __name__ == "__main__":
    Game().run()