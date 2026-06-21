import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from engine import PlanetXEngine, Obj
import os

# Initialize FastAPI and the Game Engine
app = FastAPI(title="Search for Planet X - API Backend")
game = PlanetXEngine()

# --- Pydantic Models for API Requests ---
class SurveyRequest(BaseModel):
    start: int
    end: int
    target_obj: str

class TargetRequest(BaseModel):
    sector: int

# --- API Endpoints ---
@app.get("/api/state")
def get_state():
    """Returns the current state of the game visible to the player."""
    return {
        "time": game.time,
        "current_sector": game.current_sector,
        "visible_sectors": game.visible_sectors
    }

@app.post("/api/start")
def start_game():
    """Resets the game."""
    game.reset()
    return {"message": "Game started!"}

@app.post("/api/survey")
def take_survey(req: SurveyRequest):
    """Executes a survey action."""
    try:
        obj_enum = Obj(req.target_obj)
        result = game.survey(req.start, req.end, obj_enum)
        return {"result": result, "time": game.time}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/target")
def take_target(req: TargetRequest):
    """Executes a target action."""
    result = game.target(req.sector)
    if isinstance(result, Obj):
        return {"result": result.value, "time": game.time}
    return {"error": str(result)}

# --- Frontend File Serving ---
@app.get("/", response_class=FileResponse)
def serve_ui():
    """Serves the decoupled HTML template."""
    file_path = "template.html"
    if not os.path.exists(file_path):
        return {"error": f"{file_path} not found. Ensure it is in the same directory."}
    return FileResponse(file_path)
# --- Additional Pydantic Model for Phase 2 ---
class GuessRequest(BaseModel):
    sector: int
    left_obj: str
    right_obj: str

# --- New API Endpoints ---
@app.post("/api/guess_x")
def guess_planet_x(req: GuessRequest):
    """Checks if the player correctly guessed Planet X and its neighbors."""
    is_correct = game.guess_planet_x(req.sector, req.left_obj, req.right_obj)
    return {"success": is_correct, "time": game.time}



@app.get("/api/truth")
def get_truth():
    """Returns the unhidden board for the endgame screen."""
    return {"truth": [obj.value for obj in game.board]}

@app.get("/board", response_class=FileResponse)
def serve_board():
    """Serves the interactive circular board UI."""
    file_path = "board.html"
    if not os.path.exists(file_path):
        return {"error": f"{file_path} not found. Ensure it is in the same directory."}
    return FileResponse(file_path)
if __name__ == "__main__":
    print("==========================================================")
    print("SERVER STARTING...")
    print("Open your browser and navigate to: http://127.0.0.1:8000")
    print("==========================================================")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")