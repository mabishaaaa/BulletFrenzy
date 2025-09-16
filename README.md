# 🕹️ Bullet Frenzy – 3D OpenGL Game

**CSE 423 – Computer Graphics**  
**Department of Computer Science and Engineering**  

A 3D shooting game built with **Python & OpenGL**, where you control a humanoid character to destroy incoming enemies in a bounded arena. Supports **first-person and third-person views**, auto-fire cheat mode, and dynamic enemy behavior.

---

## 🎮 Features

- **Player Controls**
  - `W` / `S` – Move forward/backward  
  - `A` / `D` – Rotate left/right  
  - `R` – Restart game  
  - `C` – Toggle cheat mode (auto-rotate & auto-fire)  
  - `V` – Toggle first-person camera  
  - Left Click – Fire bullet  
  - Right Click – Toggle first-person view  

- **Enemies**
  - Move toward the player automatically  
  - Pulsing size animation  
  - Respawn on being hit or colliding with player  

- **Camera**
  - Third-person orbit  
  - First-person behind the player  

- **HUD**
  - Displays lives, score, missed bullets  
  - Game Over message with restart option  

---

## 🖼️ Screenshots / Preview

**Third-Person View**  
![Third-Person View](screenshots/third_person.png)  

**First-Person View**  
![First-Person View](screenshots/first_person.png)  

**Gameplay / Bullets in Action**  
![Gameplay](screenshots/gameplay.gif)  

> Add your screenshots and GIFs in a `screenshots` folder in the repository.

---

## ⚡ Installation

### Clone Repository
```bash
git clone https://github.com/your-username/BulletFrenzy.git
cd BulletFrenzy
nstall Python Dependencies
pip install PyOpenGL PyOpenGL_accelerate

System Requirements

Windows: OpenGL support comes with GPU drivers

Linux: Install FreeGLUT

sudo apt-get install freeglut3 freeglut3-dev

🏃 Running the Game
python main.py

🔧 Game Settings (Optional)

pl_speed – Player movement speed

pl_rot_speed – Player rotation speed

bul_speed – Bullet speed

enemy_speed – Enemy movement speed

max_enemy – Maximum enemies

max_bul_miss – Missed bullets limit

grid – Arena size

Adjust these in the code to tune difficulty or gameplay style.

📝 Notes

Cheat mode (C) auto-rotates and fires at enemies in line of sight.

First-person view (V) simulates aiming from player’s perspective.

Missed bullets or player collision with enemies decreases lives; game ends when lives = 0 or misses ≥ limit.

🔗 References

PyOpenGL

FreeGLUT


This file is fully self-contained and ready to use.  

If you want, I can also **make a similar `README.md` for your Rain and House scene project** with screenshots and gameplay description. Do you want me to do that next?
