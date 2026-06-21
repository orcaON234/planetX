import random
from enum import Enum
from typing import List, Tuple, Dict, Union

class Obj(Enum):
    COMET = "Comet"
    ASTEROID = "Asteroid"
    DWARF = "Dwarf"
    GAS = "Gas Cloud"
    VOID = "Void"
    PLANET_X = "Planet X"

class PlanetXEngine:
    def __init__(self):
        # 12 Objects as per the rules
        self._base_objects = [
            Obj.COMET, Obj.COMET,
            Obj.ASTEROID, Obj.ASTEROID, Obj.ASTEROID, Obj.ASTEROID,
            Obj.DWARF,
            Obj.GAS, Obj.GAS,
            Obj.VOID, Obj.VOID,
            Obj.PLANET_X
        ]
        self.board: List[Obj] = []
        self.time: int = 0
        self.reset()

    def reset(self):
        """Resets the game state and generates a new valid board."""
        self.time = 0
        self.board = self._generate_valid_board()

    @property
    def current_sector(self) -> int:
        """Player starts at sector 1. Moves based on time % 12."""
        return (self.time % 12) + 1

    @property
    def visible_sectors(self) -> List[int]:
        """Returns a list of 7 visible sectors: S to S+6 (1-indexed)."""
        start = self.current_sector
        return [((start - 1 + i) % 12) + 1 for i in range(7)]

    def _generate_valid_board(self) -> List[Obj]:
        """Randomly generates boards until one passes all constraints."""
        while True:
            board = self._base_objects.copy()
            random.shuffle(board)
            if self._is_valid_board(board):
                return board

    def _is_valid_board(self, board: List[Obj]) -> bool:
        """Validates the board against all game rules. Internally 0-indexed."""
        for i, obj in enumerate(board):
            left_idx = (i - 1) % 12
            right_idx = (i + 1) % 12
            
            # Rule 1: Comets exist only in sectors 2, 3, 5, 7, 11 (Indices 1, 2, 4, 6, 10)
            if obj == Obj.COMET:
                if i not in [1, 2, 4, 6, 10]:
                    return False
                    
            # Rule 2: Asteroids are next to another asteroid
            elif obj == Obj.ASTEROID:
                if board[left_idx] != Obj.ASTEROID and board[right_idx] != Obj.ASTEROID:
                    return False
                    
            # Rule 3: Gas clouds are next to at least 1 void
            elif obj == Obj.GAS:
                if board[left_idx] != Obj.VOID and board[right_idx] != Obj.VOID:
                    return False
                    
            # Rule 4: Dwarf is not next to Planet X
            elif obj == Obj.DWARF:
                if board[left_idx] == Obj.PLANET_X or board[right_idx] == Obj.PLANET_X:
                    return False
                    
        return True

    def survey(self, start: int, end: int, obj_target: Obj) -> Union[int, str]:
        """
        Scans a range of sectors. 
        Cost: 3 time for span >= 4 sectors. 4 time for span <= 3 sectors.
        """
        if start not in self.visible_sectors or end not in self.visible_sectors:
            return "Error: Start or End sector is outside the visible window."

        # Calculate span distance wrapping around the 12-sector circle
        span = ((end - start) % 12) + 1
        
        # Advance time based on rules
        if span > 3:
            self.time += 3
        else:
            self.time += 4

        # Count objects in the span
        count = 0
        current = start
        for _ in range(span):
            idx = current - 1 # Convert to 0-index
            if self.board[idx] == obj_target:
                count += 1
            current = (current % 12) + 1
            
        return count

    def target(self, sector: int) -> Union[Obj, str]:
        """
        Scans a specific sector. Cost: 4 time.
        Returns the object type. If Planet X, returns Void to hide it.
        """
        if sector not in self.visible_sectors:
            return f"Error: Sector {sector} is outside the visible window {self.visible_sectors}."

        self.time += 4
        
        idx = sector - 1 # Convert to 0-index
        actual_obj = self.board[idx]
        
        if actual_obj == Obj.PLANET_X:
            return Obj.VOID
            
        return actual_obj

    def guess_planet_x(self, sector: int, left_obj: str, right_obj: str) -> bool:
        """
        Action to attempt winning the game. Cost: 5 time.
        Requires the correct sector and the exact objects in the adjacent sectors.
        """
        self.time += 5  # <-- Added Time Cost
        
        idx = sector - 1
        if self.board[idx] != Obj.PLANET_X:
            return False
            
        # Calculate adjacent indices wrapping around the 12-sector array
        left_idx = (idx - 1) % 12
        right_idx = (idx + 1) % 12
        
        actual_left = self.board[left_idx].value
        actual_right = self.board[right_idx].value
        
        return left_obj == actual_left and right_obj == actual_right


# ==========================================
# Quick Test / Sanity Check Execution
# ==========================================
if __name__ == "__main__":
    game = PlanetXEngine()
    
    print("=== NEW GAME STARTED ===")
    print(f"Truth Board (Hidden from Agent): {[obj.value for obj in game.board]}")
    print(f"Time: {game.time} | Player at Sector: {game.current_sector}")
    print(f"Visible Window: {game.visible_sectors}\n")

    # Example: Surveying an area
    print("Action: Surveying sectors 1 to 4 for Asteroids...")
    asteroids_found = game.survey(start=1, end=4, obj_target=Obj.ASTEROID)
    print(f"Result: Found {asteroids_found} Asteroid(s).")
    print(f"Time updated to: {game.time} | Player moved to Sector: {game.current_sector}")
    print(f"New Visible Window: {game.visible_sectors}\n")

    # Example: Targeting a sector
    target_sec = game.visible_sectors[2]
    print(f"Action: Targeting sector {target_sec}...")
    obj_found = game.target(sector=target_sec)
    print(f"Result: Sector {target_sec} contains {obj_found}.")
    print(f"Time updated to: {game.time} | Player moved to Sector: {game.current_sector}")