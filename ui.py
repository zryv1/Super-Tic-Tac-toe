import pygame
from pygame.event import Event
from ux import Ux
from typing import Literal, Tuple

class Game:
    SCREEN_WIDTH: int = 900
    SCREEN_HEIGHT: int = 900
    CLOCK = pygame.time.Clock()

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.RESIZABLE | pygame.SCALED)
        self.ux = Ux()
        self.showing_tutorial = True
        self.Run()

    def Run(self) -> None:
        self.createInterface()
        pygame.display.update()
        while True:
            for event in pygame.event.get():
                if self.checkExitPut(event):
                    pygame.quit()
                    exit()
                
                if self.showing_tutorial:
                    if event.type in [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN]:
                        self.showing_tutorial = False
                        self.createInterface()
                        pygame.display.update()
                    continue

                if self.checkRestartPut(event):
                    self.restartGame()

                if not self.ux.gameFinished and self.checkMousePut(event):
                    x = event.pos[1] // 100
                    y = event.pos[0] // 100
                    if (
                        0 <= x <= 9 and 0 <= y <= 9
                        and not self.ux.isCellOccupied((x, y), self.ux.finishMap)
                        and self.ux.checkMoveIsPossible((x, y))
                        and not self.ux.isCellOccupied((x, y), self.ux.gameMap)):
                        self.ux.changeMap((x, y), self.ux.gameMap)
                        self.ux.addMoveInMoveHistory((x, y))
                        if self.ux.checkFieldWin(self.ux.gameMap, (x, y)):
                            self.ux.changeMap((x, y), self.ux.finishMap)
                            if self.ux.checkFieldWin(self.ux.finishMap):
                                self.ux.gameFinished = True
                                self.ux.gameWin = True
                        if self.ux.checkGameFinished():
                            self.ux.gameFinished = True
                        if not self.ux.gameFinished:
                            self.ux.stepPlus()
                        self.ux.setNextPossibleMoveField()
            if self.showing_tutorial:
                self.drawTutorial()
            else:
                self.createInterface()
            pygame.display.update()
            self.CLOCK.tick(8)
    
    @staticmethod
    def checkExitPut(event: Event) -> bool:
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return True
        return False

    @staticmethod
    def checkRestartPut(event: Event) -> bool:
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_r):
            return True
        return False

    @staticmethod
    def checkMousePut(event: Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return True
        return False

    def createInterface(self) -> None:
        self.screen.fill("white")
        if self.ux.gameFinished:
            if self.ux.gameWin:
                text = [
                    f"Победили {"Крестики" if self.ux.whoseStep() == "X" else "Нолики"}!",
                    "Нажмите R, если хотите заного начать игру."]
            else:
                text = [
                    "Ничья!",
                    "Нажмите R, если хотите заного начать игру."]
            font = pygame.font.Font(None, 48)
            textSurfaces = [font.render(line, True, "black") for line in text]
            totalHeight = sum(surface.get_height() for surface in textSurfaces)
            y = (self.screen.get_height() - totalHeight) // 2
            for surface in textSurfaces:
                x = (self.screen.get_width() - surface.get_width()) // 2
                self.screen.blit(surface, (x, y))
                y += surface.get_height()
        else:
            for x in range(0, self.SCREEN_WIDTH, 100):
                for y in range(0, self.SCREEN_HEIGHT, 100):
                    pygame.draw.rect(
                        self.screen,
                        "black",
                        pygame.Rect(x, y, 100, 100),
                        width=1)
                    temp_x, temp_y = x // 100, y // 100
                    if self.ux.isCellOccupied((temp_x, temp_y), self.ux.finishMap):
                        continue
                    elif self.ux.isCellOccupied((temp_x, temp_y), self.ux.gameMap):
                        value = self.ux.ValueInCell((temp_x, temp_y), self.ux.gameMap)
                        self.fillCell((temp_x, temp_y), value, False)

            for x in range(0, self.SCREEN_WIDTH, 300):
                for y in range(0, self.SCREEN_HEIGHT, 300):
                    pygame.draw.rect(
                        self.screen,
                        "black",
                        pygame.Rect(x, y, 300, 300),
                        width=3)
                    temp_x, temp_y = x // 100, y // 100
                    if self.ux.isCellOccupied((temp_x, temp_y), self.ux.finishMap):
                        value = self.ux.ValueInCell((temp_x, temp_y), self.ux.finishMap)
                        self.fillCell((temp_x, temp_y), value, True)

            possibleMove = self.ux.nextPossibleMoveField
            greenColor = (0, 222, 0)
            if possibleMove is None:
                pygame.draw.rect(
                self.screen,
                greenColor,
                pygame.Rect(0, 0, 900, 900),
                width=3)
            else:
                x, y = possibleMove
                x, y = x * 300, y * 300
                pygame.draw.rect(
                self.screen,
                greenColor,
                pygame.Rect(y, x, 300, 300),
                width=3)

    def fillCell(self, cell: Tuple[int, int], value: Literal["X", "O", ""], isFinishMap: bool = False) -> None:
        x, y = cell
        y, x = x * 100, y * 100
        k = 100
        width = 1
        if isFinishMap:
            k = 300
            width = 3
            pygame.draw.rect(
                    self.screen,
                    "white",
                    pygame.Rect(x, y, 300, 300))
            pygame.draw.rect(
                    self.screen,
                    "black",
                    pygame.Rect(x, y, 300, 300),
                    width)
            
        if value == "X":
            startPos = (x, y)
            endPos = (x + k, y + k)
            pygame.draw.line(self.screen, "black", startPos, endPos, width)

            startPos = (x + k, y)
            endPos = (x, y + k)
            pygame.draw.line(self.screen, "black", startPos, endPos, width)

        elif value == "O":
            radius = k//2
            center = (x + radius, y + radius)
            pygame.draw.circle(self.screen, "black", center, radius, width)

    def restartGame(self) -> None:
        self.showing_tutorial = True
        self.ux.NewGame()
        self.createInterface()
        pygame.display.update()

    def drawTutorial(self) -> None:
        self.screen.fill((240, 240, 240))
        font_header = pygame.font.Font(None, 50)
        font_text = pygame.font.Font(None, 28)
        
        rules = [
            "ПРАВИЛА ИГРЫ: СУПЕР КРЕСТИКИ-НОЛИКИ",
            "",
            "1. Цель: Выиграть 3 МИНИ-ПОЛЯ в ряд на большой доске.",
            "2. Ход игрока определяет, в каком мини-поле будет ходить соперник.",
            "   (Например: ход в правый верхний угол клетки",
            "   отправит соперника в правое верхнее мини-поле).",
            "3. Поле для следующего хода всегда подсвечено ЗЕЛЁНЫМ.",
            "4. Если вас отправили в уже выигранное поле, игра 'отмотает' историю",
            "   ваших ходов назад, пока не найдет свободное направление.",
            "5. Если вся история ведет в закрытые поля — вы получаете свободный ход!",
            "",
            "Управление: ЛКМ - ход, R - рестарт, ESC - выход.",
            "",
            "--- Нажмите ЛЮБУЮ КЛАВИШУ, чтобы начать играть ---"
        ]

        y_offset = 50
        for i, line in enumerate(rules):
            color = "red" if "КРАСНЫМ" in line else "black"
            curr_font = font_header if i == 0 else font_text
            surface = curr_font.render(line, True, color)
            x_pos = (self.SCREEN_WIDTH - surface.get_width()) // 2
            self.screen.blit(surface, (x_pos, y_offset))
            y_offset += 45 if i == 0 else 35