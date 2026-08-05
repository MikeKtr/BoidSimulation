# Boid Simulation

A 2D Boid flocking simulation built with Python, Pygame, and NumPy. It includes a real-time interactive control panel to adjust flocking and avoidance forces dynamically.

## Features

- **Flocking Behaviors:**
  - **Alignment:** Match velocity with neighboring boids.
  - **Cohesion:** Steer towards the average position of nearby boids.
  - **Separation:** Avoid crowding local flockmates.
- **Environment Avoidance:**
  - **Obstacle Avoidance:** Steer away from circular obstacles.
  - **Boundary Avoidance:** Keep boids within window bounds.
- **Interactive Controls:** Real-time sliders to fine-tune steering forces during runtime.

## Requirements

Install required dependencies:

```bash
pip install pygame-ce pygame_gui numpy
```

## Running the Simulation

Run the main application:

```bash
python main.py
```
