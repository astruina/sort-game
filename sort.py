import pygame
import random

# Инициализация pygame
pygame.init()
W, H = 800, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Сортировка жидкостей")
clock = pygame.time.Clock()

# Цвета жидкостей (R, G, B)
COLORS = [
    (230, 50, 50),    # красный
    (50, 200, 50),    # зелёный
    (50, 120, 230),   # синий
    (240, 200, 50),   # жёлтый
    (240, 140, 50),   # оранжевый
    (180, 60, 200),   # фиолетовый
    (50, 220, 220),   # голубой
    (240, 100, 150),  # розовый
]

# Размеры колб
TW, TH = 70, 220      # ширина и высота колбы
LAYERS = 5            # количество слоёв в колбе
LH = TH // LAYERS     # высота одного слоя (55 пикселей)


def new_game(n_colors=4):
    """Создаёт новую игру: перемешивает цвета и раскладывает по колбам."""
    layers = []
    for c in COLORS[:n_colors]:
        layers += [c] * LAYERS
    random.shuffle(layers)
    tubes = []
    for i in range(n_colors + 2):
        t = []
        if i < n_colors:
            t = layers[i * LAYERS:(i + 1) * LAYERS]
        tubes.append(t)
    return tubes


def can_pour(a, b):
    """Проверяет, можно ли перелить из колбы a в колбу b."""
    if not a:
        return False
    if len(b) >= LAYERS:
        return False
    if not b:
        return True
    return a[-1] == b[-1]


def pour(a, b):
    """Переливает все одинаковые верхние слои из a в b."""
    color = a[-1]
    while a and a[-1] == color and len(b) < LAYERS:
        b.append(a.pop())


def is_win(tubes):
    """Проверяет условие победы: каждая колба пустая или полная одного цвета."""
    return all(
        len(t) in (0, LAYERS) and (not t or len(set(t)) == 1)
        for t in tubes
    )


def tube_rect(i, lift=0):
    """Возвращает прямоугольник колбы по её номеру (с учётом подъёма)."""
    cols = 6
    x = 60 + (i % cols) * (TW + 30)
    y = 120 + (i // cols) * (TH + 60) - lift
    return pygame.Rect(x, y, TW, TH)


# --- Запуск игры ---
tubes = new_game(4)       # 4 цвета + 2 пустые колбы
selected = None           # выбранная колба
hover = -1                # колба под мышью
font = pygame.font.SysFont("Arial", 24, bold=True)
big_font = pygame.font.SysFont("Arial", 48, bold=True)

running = True
while running:
    mx, my = pygame.mouse.get_pos()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        elif e.type == pygame.MOUSEBUTTONDOWN:
            # Кнопка "Новая игра"
            if pygame.Rect(W - 200, 20, 180, 45).collidepoint(mx, my):
                tubes = new_game(4)
                selected = None
                continue

            # Клик по колбе
            clicked = -1
            for i in range(len(tubes)):
                r = tube_rect(i, 30 if i == selected else 0)
                if r.collidepoint(mx, my):
                    clicked = i
                    break

            if clicked != -1:
                if selected is None:
                    if tubes[clicked]:
                        selected = clicked
                elif selected == clicked:
                    selected = None
                else:
                    if can_pour(tubes[selected], tubes[clicked]):
                        pour(tubes[selected], tubes[clicked])
                    selected = None

    # --- Рисование ---
    screen.fill((40, 45, 60))  # фон

    # Заголовок
    title = font.render("Сортировка жидкостей", True, (220, 220, 240))
    screen.blit(title, (20, 25))

    # Кнопка "Новая игра"
    btn_rect = pygame.Rect(W - 200, 20, 180, 45)
    btn_hover = btn_rect.collidepoint(mx, my)
    btn_color = (80, 180, 120) if btn_hover else (60, 140, 90)
    pygame.draw.rect(screen, btn_color, btn_rect, border_radius=10)
    screen.blit(font.render("Новая игра", True, (255, 255, 255)), (W - 175, 30))

    # Колбы
    for i, tube in enumerate(tubes):
        lift = 30 if i == selected else (10 if i == hover else 0)
        r = tube_rect(i, lift)

        # Рамка колбы
        pygame.draw.rect(screen, (180, 190, 200), r, 4, border_radius=8)
        pygame.draw.rect(screen, (180, 190, 200), (r.x, r.bottom - 10, r.w, 10))

        # Слои жидкости
        for j, color in enumerate(tube):
            y = r.bottom - (j + 1) * LH
            pygame.draw.rect(screen, color, (r.x + 4, y + 2, r.w - 8, LH - 3))
            # Блик
            highlight = (min(255, color[0] + 60),
                         min(255, color[1] + 60),
                         min(255, color[2] + 60))
            pygame.draw.rect(screen, highlight, (r.x + 8, y + 4, 10, LH - 10))

        # Подсветка выбранной колбы
        if i == selected:
            pygame.draw.rect(screen, (255, 230, 80), r, 4, border_radius=8)

    # Обновляем hover
    hover = -1
    for i in range(len(tubes)):
        r = tube_rect(i, 30 if i == selected else 0)
        if r.collidepoint(mx, my):
            hover = i
            break

    # Экран победы
    if is_win(tubes):
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        txt = big_font.render("ПОБЕДА!", True, (100, 255, 150))
        screen.blit(txt, (W // 2 - txt.get_width() // 2, H // 2 - 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()