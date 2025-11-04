import pygame
import random
import sys

WIDTH, HEIGHT = 800, 580
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bingo 60")
clock = pygame.time.Clock()
font_big = pygame.font.SysFont(None, 72)
font_mid = pygame.font.SysFont(None, 40)
font_small = pygame.font.SysFont(None, 26)

def generate_bingo_card():
    card = []
    ranges = [
        range(1, 16),
        range(16, 31),
        range(31, 46),
        range(46, 61),
        range(61, 76)
    ]
    for col in range(5):
        nums = list(ranges[col])
        random.shuffle(nums)
        col_nums = nums[:5]
        card.append(col_nums)
    card[2][2] = "FREE"
    return card

def find_number_on_card(card, number):
    for c in range(5):
        for r in range(5):
            if card[c][r] == number:
                return c, r
    return None

def has_bingo(marked):
    for r in range(5):
        if all(marked[c][r] for c in range(5)):
            return True
    for c in range(5):
        if all(marked[c][r] for r in range(5)):
            return True
    if all(marked[i][i] for i in range(5)):
        return True
    if all(marked[4 - i][i] for i in range(5)):
        return True
    return False

def count_reach_lines(marked):
    reach = 0
    for r in range(5):
        row_marks = [marked[c][r] for c in range(5)]
        if row_marks.count(True) == 4:
            reach += 1
    for c in range(5):
        col_marks = [marked[c][r] for r in range(5)]
        if col_marks.count(True) == 4:
            reach += 1
    diag1 = [marked[i][i] for i in range(5)]
    if diag1.count(True) == 4:
        reach += 1
    diag2 = [marked[4 - i][i] for i in range(5)]
    if diag2.count(True) == 4:
        reach += 1
    return reach

def draw_card(surface, card, marked, x, y, current_number, cell_size=60, title="YOU"):
    # タイトルは白背景の上なので濃いめの文字で
    title_surf = font_small.render(title, True, (40, 40, 40))
    surface.blit(title_surf, (x, y - 28))
    for c in range(5):
        for r in range(5):
            rect = pygame.Rect(x + c * cell_size, y + r * cell_size, cell_size, cell_size)

            base_color = (238, 235, 225)
            if card[c][r] == current_number:
                base_color = (255, 245, 180)

            pygame.draw.rect(surface, base_color, rect)
            pygame.draw.rect(surface, (190, 160, 80), rect, 2)

            value = card[c][r]
            if value == "FREE":
                text = font_small.render("FREE", True, (0, 120, 0))
            else:
                text = font_small.render(str(value), True, (40, 40, 40))
            text_rect = text.get_rect(center=rect.center)
            surface.blit(text, text_rect)

            if marked[c][r]:
                pygame.draw.circle(surface, (0, 0, 0), rect.center, cell_size // 2 - 6)

def make_new_game():
    player_card = generate_bingo_card()
    cpu_card = generate_bingo_card()

    player_marked = [[False for _ in range(5)] for _ in range(5)]
    cpu_marked = [[False for _ in range(5)] for _ in range(5)]
    player_marked[2][2] = True
    cpu_marked[2][2] = True

    numbers_deck = list(range(1, 76))
    random.shuffle(numbers_deck)

    return {
        "player_card": player_card,
        "cpu_card": cpu_card,
        "player_marked": player_marked,
        "cpu_marked": cpu_marked,
        "numbers_deck": numbers_deck,
        "current_number": None,
        "game_over": False,
        "winner_text": "",
        "drawing": False,
        "draw_timer": 0.0,
        "draw_target": None
    }

def main():
    state = make_new_game()

    # ここを下げた（190にした）
    player_x, player_y = 60, 190
    cpu_x, cpu_y = 460, 190
    cell_size = 60

    while True:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    state = make_new_game()
                if event.key == pygame.K_SPACE and not state["game_over"]:
                    if not state["drawing"]:
                        if state["numbers_deck"]:
                            state["drawing"] = True
                            state["draw_timer"] = 0.8
                            state["draw_target"] = state["numbers_deck"][0]
                        else:
                            state["game_over"] = True
                            state["winner_text"] = "NO MORE NUMBERS"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not state["game_over"]:
                if state["current_number"] is not None:
                    mx, my = event.pos
                    for c in range(5):
                        for r in range(5):
                            rect = pygame.Rect(player_x + c * cell_size, player_y + r * cell_size, cell_size, cell_size)
                            if rect.collidepoint(mx, my):
                                value = state["player_card"][c][r]
                                if value == state["current_number"]:
                                    state["player_marked"][c][r] = True
                                    if has_bingo(state["player_marked"]):
                                        state["game_over"] = True
                                        state["winner_text"] = "YOU WIN!"

        if state["drawing"]:
            state["draw_timer"] -= dt
            if state["draw_timer"] <= 0:
                target = state["draw_target"]
                if state["numbers_deck"] and state["numbers_deck"][0] == target:
                    state["numbers_deck"].pop(0)
                state["current_number"] = target
                pos = find_number_on_card(state["cpu_card"], target)
                if pos is not None:
                    c, r = pos
                    state["cpu_marked"][c][r] = True
                    if has_bingo(state["cpu_marked"]):
                        state["game_over"] = True
                        state["winner_text"] = "CPU WIN!"
                state["drawing"] = False
            else:
                state["current_number"] = random.randint(1, 75)

        for i in range(HEIGHT):
            color = (20, 90 + i // 8, 40 + i // 8)
            pygame.draw.line(screen, color, (0, i), (WIDTH, i))

        # 白いパネルはそのまま
        panel_rect = pygame.Rect(20, 130, 760, 420)
        pygame.draw.rect(screen, (250, 250, 252), panel_rect, border_radius=12)
        pygame.draw.rect(screen, (200, 200, 210), panel_rect, 2, border_radius=12)

        title = font_mid.render("BINGO RACE", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 25))

        if state["current_number"] is not None:
            num_surf = font_big.render(str(state["current_number"]), True, (255, 230, 60))
            screen.blit(num_surf, (WIDTH // 2 - num_surf.get_width() // 2, 70))
        else:
            info = font_small.render("SPACE: draw number  /  R: restart", True, (240, 240, 240))
            screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 80))

        draw_card(screen, state["player_card"], state["player_marked"], player_x, player_y, state["current_number"], cell_size, "YOUR CARD")
        draw_card(screen, state["cpu_card"], state["cpu_marked"], cpu_x, cpu_y, state["current_number"], cell_size, "CPU CARD")

        player_reach = count_reach_lines(state["player_marked"])
        cpu_reach = count_reach_lines(state["cpu_marked"])

        # リーチ表示の位置を固定
        if player_reach > 0 and not state["game_over"]:
            reach_surf = font_small.render(f"YOU REACH! x{player_reach}", True, (200, 80, 0))
            screen.blit(reach_surf, (35, 140))

        if cpu_reach > 0 and not state["game_over"]:
            reach_surf2 = font_small.render(f"CPU REACH x{cpu_reach}", True, (0, 80, 160))
            screen.blit(reach_surf2, (WIDTH - 210, 140))

        remain_text = font_small.render(f"Numbers left: {len(state['numbers_deck'])}", True, (230, 230, 230))
        screen.blit(remain_text, (20, HEIGHT - 30))

        if state["game_over"]:
            win_surf = font_mid.render(state["winner_text"], True, (255, 255, 0))
            screen.blit(win_surf, (WIDTH // 2 - win_surf.get_width() // 2, HEIGHT - 90))
            info2 = font_small.render("Press R to restart", True, (240, 240, 240))
            screen.blit(info2, (WIDTH // 2 - info2.get_width() // 2, HEIGHT - 60))

        pygame.display.flip()

if __name__ == "__main__":
    main()
