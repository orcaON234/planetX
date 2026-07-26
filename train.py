import os
from gym import PlanetXGymEnv  # Assuming your environment file is named gym.py
from sb3_contrib import MaskablePPO
from stable_baselines3.common.callbacks import CheckpointCallback

# --- Configuration ---
MODEL_PATH = "./models/planetX_latest"
LOG_DIR = "./tensorboard_logs/"
SAVE_DIR = "./models/checkpoints/"
SAVE_FREQ = 100000  # Save a checkpoint every 100k steps
TOTAL_TIMESTEPS = 5_000_000

def main():
    # 1. Initialize the Environment
    env = PlanetXGymEnv()

    # 2. Setup Checkpoint Callback
    # This automatically saves models like 'planetX_model_100000_steps.zip'
    checkpoint_callback = CheckpointCallback(
        save_freq=SAVE_FREQ,
        save_path=SAVE_DIR,
        name_prefix="planetX_ckpt"
    )

    # 3. Load or Create the Model
    if os.path.exists(MODEL_PATH + ".zip"):
        print(f"Loading existing model from {MODEL_PATH}...")
        # Load the model and attach the environment
        model = MaskablePPO.load(MODEL_PATH, env=env, tensorboard_log=LOG_DIR)
    else:
        print("No existing model found. Starting fresh training...")
        # MultiInputPolicy handles the spaces.Dict observation space automatically
        model = MaskablePPO(
            "MultiInputPolicy", 
            env, 
            verbose=1, 
            tensorboard_log=LOG_DIR,
            learning_rate=0.0003,
            gamma=0.99
        )

    # 4. Train the Agent
    print("Starting training (Press Ctrl+C to stop at any time)...")
    try:
        # reset_num_timesteps=False ensures the TensorBoard graphs don't reset to 0
        model.learn(
            total_timesteps=TOTAL_TIMESTEPS, 
            callback=checkpoint_callback,
            reset_num_timesteps=False 
        )
    except KeyboardInterrupt:
        print("\nTraining interrupted by user. Saving current state...")
    finally:
        # 5. Save the final/interrupted state
        model.save(MODEL_PATH)
        print(f"Model safely saved to {MODEL_PATH}.")
        env.close()

if __name__ == "__main__":
    main()