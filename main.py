import copy
import math
import random
import sys
import time
import pygame
import asyncio

# ==========================================
# 3. VIEW & CONTROLLER: Pygame GUI
# ==========================================
WIDTH, HEIGHT = 800, 800
CELL_SIZE = 100
BG_COLOR = (211, 227, 215)
BG_COLOR_2 = (147, 184, 156)
LINE_COLOR = (1, 50, 32)
X_COLOR = (84, 84, 84)
O_COLOR = (242, 235, 211)

screen = pygame.display.set_mode((WIDTH, HEIGHT))

piece_1 = pygame.image.load('assets/piece.png').convert_alpha()
piece_2 = pygame.image.load('assets/piece_2.png').convert_alpha()

class Logic:

    def __init__(self):
        self.board = [[' ' for _ in range(8)] for _ in range(8)]
        self.board[3][3] = 'O'
        self.board[4][3] = 'X'
        self.board[3][4] = 'X'
        self.board[4][4] = 'O'
        self.current_player = 'X'
        self.fliplist_current = []

    def get_legal_moves(self) -> list[tuple[int, int]]:
        moves: list[tuple[int, int]] = []
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == ' ' and self.get_flips(r, c):
                    moves.append((r,c))
        return moves

    def get_flips(self, row: int, col: int) -> list[tuple[int, int]]:
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1),  (1, 0),  (1, 1)]
        flip_list: list[tuple[int, int]] = []
        for d in directions:
            r = row
            c = col
            check_cell = (r + d[0], c + d[1])
            current_flips: list[tuple[int, int]] = []
            true_flip = False
            while 0<=check_cell[0]<= 7 and 0<=check_cell[1]<= 7:
                if self.current_player != self.board[check_cell[0]][check_cell[1]] and self.board[check_cell[0]][check_cell[1]] != ' ':
                    current_flips.append((check_cell[0],check_cell[1]))
                elif self.board[check_cell[0]][check_cell[1]] == ' ':
                    break
                elif self.current_player == self.board[check_cell[0]][check_cell[1]]:
                    true_flip = True
                    break
                r = check_cell[0]
                c = check_cell[1]
                check_cell = (r + d[0], c + d[1])
            if true_flip:
                for r1, c1 in current_flips:
                    flip_list.append((r1, c1))

        return flip_list

    def make_move(self, row: int, col: int) -> None:
       # print(f"{self.current_player} plays ({row}, {col})")
        if self.board[row][col] != ' ' or len(self.get_flips(row, col)) == 0:
            raise ValueError(f"Illegal move at ({row}, {col})")
        self.board[row][col] = self.current_player
     #   print(f"{self.current_player} flipped {self.get_flips(row, col)}")
        self.flip(row, col)
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        # print(self.board)

    def undo_move(self, flipped, row: int, col: int) -> None:
        candidates = self.fliplist_current if flipped is None else flipped
        for r, c in candidates:
            if self.board[r][c] == 'X':
                self.board[r][c] ='O'
            elif self.board[r][c] == 'O':
                self.board[r][c] ='X'
        self.board[row][col] = ' '
        self.current_player = 'O' if self.current_player == 'X' else 'X'

    def flip(self, row: int, col: int) -> None:
        flip_list = self.get_flips(row, col)
        self.fliplist_current = flip_list

        for fr, fc in flip_list:

            self.board[fr][fc] = self.current_player
                
            
    def check_winner(self) -> str | None:
        xcount = 0
        ocount = 0
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == 'X':
                    xcount+=1
                elif self.board[r][c] == 'O':
                    ocount +=1

        if xcount>ocount:
            return 'X'
        elif ocount>xcount:
            return 'O'
        else:
            return None



    def is_terminal(self) -> bool:
        if len(self.get_legal_moves()) > 0:
            return False

        self.current_player = 'X' if self.current_player == 'O' else 'O'

        if len(self.get_legal_moves()) ==0:
            self.current_player = 'X' if self.current_player == 'O' else 'O'
            return True
        else:
            self.current_player = 'X' if self.current_player == 'O' else 'O'
            return False

class RandomBot:
    def __init__(self, name: str = "RandomBot"):
        self.name = name
        self.nodes_visited = 1


    def choose_move(self, game: Logic) -> tuple[int, int]:
        return random.choice(game.get_legal_moves())

class MinimaxBot:

    weight = [
    [ 100, -20, 10,  5,  5, 10, -20, 100],
    [ -20, -50, -2, -2, -2, -2, -50, -20],
    [  10,  -2,  1,  1,  1,  1,  -2,  10],
    [   5,  -2,  1,  0,  0,  1,  -2,   5],
    [   5,  -2,  1,  0,  0,  1,  -2,   5],
    [  10,  -2,  1,  1,  1,  1,  -2,  10],
    [ -20, -50, -2, -2, -2, -2, -50, -20],
    [ 100, -20, 10,  5,  5, 10, -20, 100],
]

    def __init__(self, max_depth, name: str = "MinimaxBot"):
        self.name = name
        self.nodes_visited = 0
        self.max_depth = max_depth


    def choose_move(self, game: Logic) -> tuple[int, int]:
        alpha = -math.inf
        beta = math.inf

        self.nodes_visited = 0
        ai_mark = game.current_player
        best_score = -math.inf
        best_move = None


        for move in game.get_legal_moves():
            flipped = game.get_flips(*move)
            game.make_move(*move)
            score = self._minimax(game, depth=1, is_maximizing=False, alpha=alpha, beta=beta, ai_mark=ai_mark)
            game.undo_move(flipped, *move)


            if score > best_score:
                best_score = score
                best_move = move


        return best_move


    def _minimax(self, game: Logic, depth: int, is_maximizing: bool, alpha: float, beta: float, ai_mark: str) -> int:
        self.nodes_visited += 1
        winner = game.check_winner()
        moves = game.get_legal_moves()
        self_mark = 'O' if ai_mark == 'X' else 'X'

        if game.is_terminal(): 
            if winner == ai_mark:
                return 1000000
            elif winner == self_mark:
                return -1000000
            return 0

        if len(moves) ==0:
            game.current_player = 'O' if game.current_player == 'X' else 'X'
            score = self._minimax(game, depth, not is_maximizing, alpha, beta, ai_mark)
            game.current_player = 'O' if game.current_player == 'X' else 'X'
            
            return score
                
        if depth == self.max_depth:
                return self.evaluate(game, ai_mark)
            
        if is_maximizing:
            best_score = -math.inf
            for m in moves:
                flipped = game.get_flips(m[0],m[1])
                game.make_move(m[0], m[1])
                score = self._minimax(game, depth+1, False, alpha, beta, ai_mark)
                game.undo_move(flipped, m[0], m[1])
                if (score > best_score):
                    best_score = score
                alpha = max(best_score, alpha)

                if alpha >= beta:
                    break

            return best_score

        else:
            best_score = math.inf
            for m in moves:
                flipped = game.get_flips(m[0],m[1])
                game.make_move(m[0], m[1])
                score = self._minimax(game, depth+1, True, alpha, beta, ai_mark)
                game.undo_move(flipped, m[0], m[1])
                if (score < best_score):
                    best_score = score
                beta = min(best_score, beta)

                if alpha >= beta:
                    break

            return best_score

    def evaluate(self, game: Logic, ai_mark):
        self_mark = 'O' if ai_mark == 'X' else 'X'

        score = 0
        for r in range(8):
            for c in range(8):
                current = game.board[r][c]
                if current == ai_mark:
                    score+=self.weight[r][c]
                elif current == self_mark:
                    score -= self.weight[r][c]
        return score


class Othello:
    def __init__(self, player_X, player_O):
        self.game = Logic()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.players = {'X': player_X, 'O': player_O}
        # self.last_status = "Your Turn (X) - Press R to Reset"

        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))

    def draw_board(self):
        self.screen.fill(BG_COLOR)
        # Grid lines
        for i in range(0, 9):
            pygame.draw.line(self.screen, LINE_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), 1)
            pygame.draw.line(self.screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT), 1)

        for j in range(0, 8):
            for k in range(0,8):
                if (j+k)%2 == 1:
                    rect = pygame.Rect(j*CELL_SIZE + 1, k*CELL_SIZE +1, CELL_SIZE -1, CELL_SIZE-1)
                    pygame.draw.rect(self.screen, BG_COLOR_2, rect)

        for r in range(8):
            for c in range(8):
                mark = self.game.board[r][c]
                piece_x = c * CELL_SIZE
                piece_y = r * CELL_SIZE

                if mark == 'X':
                    screen.blit(piece_1,(piece_x, piece_y))

                if mark == 'O':
                    screen.blit(piece_2,(piece_x, piece_y))

    def draw_caption(self):
        self.font = pygame.font.SysFont('Arial', 25)
        if self.game.is_terminal():
            winner = self.game.check_winner()
            if winner == 'O':
                caption = "Winner: AI!"
            elif winner == 'X':
                caption = "Winner: You!"
            else:
                caption = "Draw!"
        else:
            if self.game.current_player == 'X':
                caption = f"Current Player: You (Dark Purple)"
            else:
                caption = f"Current Player: AI (Light Purple)"

        text = self.font.render(caption, True, (0,0,0))
        text_rect = text.get_rect(topleft=(10, HEIGHT - 30))
        self.screen.blit(text, text_rect)


    async def run(self):
        clock = pygame.time.Clock()
     #   start_time = pygame.time.get_ticks()
        while True:
            active_agent = self.players[self.game.current_player]

            if self.game.is_terminal() == False and len(self.game.get_legal_moves()) == 0:
                passer = self.game.current_player
                self.game.current_player = 'O' if passer == 'X' else 'X'
                active_agent = self.players[self.game.current_player]

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.game = Logic()
                        self.last_status = "Game Reset! Press R anytime."
            
                if event.type == pygame.MOUSEBUTTONDOWN and active_agent == None and not self.game.is_terminal():
                    col = int(event.pos[0] / CELL_SIZE)
                    row = int(event.pos[1] / CELL_SIZE)
                    if len(self.game.get_legal_moves()) == 0:
                        self.game.current_player = 'O' if self.game.current_player == 'X' else 'X'
                    if ((row, col) in self.game.get_legal_moves()):
                        self.game.make_move(row, col)
                     #   start_time = pygame.time.get_ticks()

            if active_agent is not None and not self.game.is_terminal():
                #  if pygame.time.get_ticks() - start_time >= 300:
                    row, col = active_agent.choose_move(self.game)
                    self.game.make_move(row, col)
                #    start_time = pygame.time.get_ticks()

            if self.game.is_terminal():
                winner = self.game.check_winner()
                result = f"Winner: {winner}!" if winner else "Draw!"
                pygame.display.set_caption(f"GAME OVER - {result} | Press R to Restart")
            else:
                pygame.display.set_caption(f"You are Player 1 (dark purple). Good luck!")

            self.draw_board()
            self.draw_caption()
            pygame.display.flip()

            clock.tick(60)
            await asyncio.sleep(0)


async def main():
    game = Othello(player_X=None, player_O=MinimaxBot(5))
    await game.run()

asyncio.run(main())
