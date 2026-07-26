import gymnasium as gym
from gymnasium import spaces
import numpy as np
from engine import PlanetXEngine, Obj

class PlanetXGymEnv(gym.Env):
    def __init__(self):
        super(PlanetXGymEnv, self).__init__()
        self.engine = PlanetXEngine()
        
        # Max steps to prevent infinite computation loops
        self.max_steps = 400
        self.current_step = 0
        
        # MultiDiscrete: [ActionType(3), Sec1(12), Sec2(12), ObjM(5), ObjL(5), ObjR(5)]
        self.action_space = spaces.MultiDiscrete([3, 12, 12, 5, 5, 5])
        
        self.observation_space = spaces.Dict({
            "time": spaces.Box(low=0.0, high=1.0, shape=(1,), dtype=np.float32),
            "position": spaces.Discrete(12),
            # 12x7 Probability Tensor
            "notebook": spaces.Box(low=0.0, high=1.0, shape=(12, 7), dtype=np.float32)
        })

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.engine.reset()
        self.current_step = 0
        
        # Initialize the 12x7 tensor with uniform probability distribution (1/7)
        self.notebook = np.full((12, 7), 1/7, dtype=np.float32)
        
        return self._get_obs(), {}

    def step(self, action):
        self.current_step += 1
        reward = 0
        terminated = False
        truncated = False
        
        # --- (Action Execution Logic Goes Here) ---
        # Parse action[0] to determine Survey, Target, or Guess.
        # Deduct time penalties, apply +2 deduction rewards, etc.
        # Update self.notebook based on the engine results.
        
        # 1. Check Forced Termination (> 400 steps)
        if self.current_step >= self.max_steps:
            truncated = True
            reward -= 800  # Huge negative penalty for computation waste
            
        # 2. Return standard Gymnasium tuple
        return self._get_obs(), reward, terminated, truncated, {}

    def _get_obs(self):
        """Compiles the observation state."""
        return {
            "time": np.array([self.engine.time / 120.0], dtype=np.float32), # Scaled
            "position": self.engine.current_sector - 1, # 0-11 integer for SB3's one-hot
            "notebook": self.notebook
        }

    def action_masks(self) -> np.ndarray:
        """
        Action Masking for sb3-contrib MaskablePPO.
        Returns a 1D boolean array of length 42 (sum of MultiDiscrete dims).
        """
        # Sum of dimensions: 3 + 12 + 12 + 5 + 5 + 5 = 42
        mask = np.ones(42, dtype=np.int8) 
        
        visible = self.engine.visible_sectors
        
        # Dimension 2: Sector 1 (Indices 3 to 14)
        # Apply mask: Target and Survey require Sector 1 to be visible
        for i in range(12):
            if (i + 1) not in visible:
                mask[3 + i] = 0
                
        # Dimension 3: Sector 2 (Indices 15 to 26)
        # Apply mask: Survey requires Sector 2 to be visible
        for i in range(12):
            if (i + 1) not in visible:
                mask[15 + i] = 0

        # Note: sb3-contrib evaluates masking independently per sub-action.
        # This mask globally restricts the agent from outputting hidden sectors 
        # for ANY action, strictly enforcing the visual window rules.
        
        return mask