from typing import Tuple, Literal, List

class Ux:
	def __init__(self):
		self.NewGame()
	
	def NewGame(self):
		self.step: int = 0
		self.gameFinished: bool = False
		self.gameWin: bool = False
		self.moveHistory: List[Tuple[int, int]] = []
		self.nextPossibleMoveField: Tuple[int, int] | None = None

		self.gameMap: List[List[Literal["X", "O", ""]]] = [["" for _ in range(9)] for _ in range(9)]
		self.finishMap: List[List[Literal["X", "O", ""]]] = [["" for _ in range(3)] for _ in range(3)]

	def isCellOccupied(self, cell: Tuple[int, int], levelMap: List[List[Literal["X", "O", ""]]] | None = None) -> bool:
		if levelMap:
			value = self.ValueInCell(cell, levelMap)
		else:
			value = self.getPossibleFieldMove(cell)
		return len(value) == 1
	
	def ValueInCell(self, cell: Tuple[int, int], levelMap: List[List[Literal["X", "O", ""]]]) -> Literal["X", "O", ""]:
		x, y = cell
		if len(levelMap) == len(self.finishMap):
			x, y = x // 3, y // 3
		return levelMap[x][y]
	
	def stepPlus(self) -> None:
		self.step += 1
	
	def whoseStep(self) -> Literal["X", "O"]:
		if self.step % 2 == 0:
			return "X"
		return "O"

	def changeMap(self, cell: Tuple[int, int], levelMap: List[List[Literal["X", "O", ""]]]) -> None:
		whoseStep = self.whoseStep()
		x, y = cell
		if len(levelMap) == len(self.finishMap):
			x, y = x // 3, y // 3
		levelMap[x][y] = whoseStep

	def checkFieldWin(self, levelMap: List[List[Literal["X", "O", ""]]], anyCellInField: Tuple[int, int] = (0, 0)) -> bool:
		x, y = anyCellInField
		x, y = x - x % 3, y - y % 3
		if len(levelMap) == len(self.finishMap):
			x, y = 0, 0
		if ((levelMap[x+0][y+0] != "" and levelMap[x+0][y+0] == levelMap[x+0][y+1] == levelMap[x+0][y+2])
			or
			(levelMap[x+1][y+0] != "" and levelMap[x+1][y+0] == levelMap[x+1][y+1] == levelMap[x+1][y+2])
			or
			(levelMap[x+2][y+0] != "" and levelMap[x+2][y+0] == levelMap[x+2][y+1] == levelMap[x+2][y+2])
			or
			(levelMap[x+0][y+0] != "" and levelMap[x+0][y+0] == levelMap[x+1][y+0] == levelMap[x+2][y+0])
			or
			(levelMap[x+0][y+1] != "" and levelMap[x+0][y+1] == levelMap[x+1][y+1] == levelMap[x+2][y+1])
			or
			(levelMap[x+0][y+2] != "" and levelMap[x+0][y+2] == levelMap[x+1][y+2] == levelMap[x+2][y+2])
			or
			(levelMap[x+0][y+0] != "" and levelMap[x+0][y+0] == levelMap[x+1][y+1] == levelMap[x+2][y+2])
			or
			(levelMap[x+0][y+2] != "" and levelMap[x+0][y+2] == levelMap[x+1][y+1] == levelMap[x+2][y+0])
			):
			return True
		return False
	
	def setNextPossibleMoveField(self) -> None:
		while self.moveHistory:
			lastMove = self.moveHistory[-1]
			if not self.isCellOccupied(lastMove) and self.fieldHasEmptyCell(lastMove):
				field = (lastMove[0] % 3, lastMove[1] % 3)
				self.nextPossibleMoveField = field
				break
			self.moveHistory.pop()
		if not self.moveHistory:
			self.nextPossibleMoveField = None
	
	def checkMoveIsPossible(self, cell: Tuple[int, int]) -> bool:
		x, y = cell
		x, y = x // 3, y // 3
		field = (x, y)
		if self.nextPossibleMoveField is None:
			return True
		return field == self.nextPossibleMoveField
	
	def getPossibleFieldMove(self, cell: Tuple[int, int]) -> Literal["X", "O", ""]:
		x, y = cell
		x, y = x % 3, y % 3
		return self.finishMap[x][y]

	def addMoveInMoveHistory(self, cell: Tuple[int, int]) -> None:
		self.moveHistory.append(cell)

	def fieldHasEmptyCell(self, anyCellInField: Tuple[int, int]) -> bool:
		x, y = anyCellInField
		x, y = x % 3 * 3, y % 3 * 3
		for k in range(len(self.finishMap)):
			for l in range(len(self.finishMap)):
				if not self.isCellOccupied((x+k, y+l), self.gameMap):
					return True
		return False

	def checkGameFinished(self) -> bool:
		for x in range(len(self.gameMap)):
			for y in range(len(self.gameMap)):
				if self.isCellOccupied((x, y), self.finishMap):
					continue
				if not self.isCellOccupied((x, y), self.gameMap):
					return False
		return True