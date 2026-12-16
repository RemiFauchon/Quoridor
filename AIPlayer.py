import random
from collections import deque


class AIPlayer:
    def make_move(self, game):
        return self.evaluate_action(game)

    def evaluate_action(self, game):
        my_pos = game.p2_pos
        opp_pos = game.p1_pos

        my_path = self.shortest_path(game, my_pos, game.GRID_SIZE[1] - 1)
        opp_path = self.shortest_path(game, opp_pos, 0)

        my_dist = len(my_path) if my_path else 999
        opp_dist = len(opp_path) if opp_path else 999

        if my_dist <= opp_dist:
            return ("move", my_path[0]) if my_path else ("move", my_pos)

        best_action = ("move", my_path[0] if my_path else my_pos)
        best_score = -my_dist

        wall_candidates = []
        for step in opp_path[:3]:
            x, y = step
            wall_candidates.append(("h", (x, y)))
            wall_candidates.append(("v", (x, y)))

        for wall_type, pos in random.sample(wall_candidates, min(8, len(wall_candidates))):
            if not game.place_wall(wall_type, pos):
                continue

            score = self.evaluate_wall(game, opp_pos, wall_type, pos)

            # rollback
            if wall_type == "h":
                game.h_walls.remove(pos)
            else:
                game.v_walls.remove(pos)

            if score > best_score:
                best_score = score
                best_action = ("wall", wall_type, pos)

        return best_action

    def shortest_path(self, game, start, goal_row):
        size = game.GRID_SIZE[0]
        q = deque([(start, [start])])
        visited = {start}

        while q:
            (x, y), path = q.popleft()

            if y == goal_row:
                return path[1:]

            for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
                nx, ny = x + dx, y + dy

                if not (0 <= nx < size and 0 <= ny < size):
                    continue

                if (nx, ny) in visited:
                    continue

                if self.blocked(game, (x, y), (nx, ny)):
                    continue

                visited.add((nx, ny))
                q.append(((nx, ny), path + [(nx, ny)]))

        return []

    def blocked(self, game, a, b):
        ax, ay = a
        bx, by = b

        for wx, wy in game.h_walls:
            if ay == wy and by == wy + 1 and wx <= ax < wx + 2:
                return True
            if by == wy and ay == wy + 1 and wx <= bx < wx + 2:
                return True

        for wx, wy in game.v_walls:
            if ax == wx and bx == wx + 1 and wy <= ay < wy + 2:
                return True
            if bx == wx and ax == wx + 1 and wy <= by < wy + 2:
                return True

        return False

    def get_wall_candidates(self, game):
        size = game.GRID_SIZE[0]
        walls = []

        for x in range(size - 1):
            for y in range(size - 1):
                walls.append(("h", (x, y)))
                walls.append(("v", (x, y)))

        return walls

    def is_valid_wall(self, game, wall_type, pos):
        x, y = pos
        size = game.GRID_SIZE[0]

        if not (0 <= x < size - 1 and 0 <= y < size - 1):
            return False

        if wall_type == "h" and pos in game.h_walls:
            return False
        if wall_type == "v" and pos in game.v_walls:
            return False

        return True

    def evaluate_wall(self, game, opp_pos, wall_type, pos):
        before = self.shortest_path(game, opp_pos, 0)

        if wall_type == "h":
            game.h_walls.append(pos)
        else:
            game.v_walls.append(pos)

        after = self.shortest_path(game, opp_pos, 0)

        if wall_type == "h":
            game.h_walls.remove(pos)
        else:
            game.v_walls.remove(pos)

        if not after:
            return 1000

        return (len(after) - len(before)) - 2