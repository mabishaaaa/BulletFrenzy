from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math
import random

width, height = 1000,800
aspect_ratio = width / float(height)

grid = 400 
tile = 40      

FOVY = 90.0
Z_NEAR, Z_FAR = 0.1, 2000.0


pl_speed = 6.0          
pl_rot_speed = 3.0       
gun_size = 30

# Bullets
bul_speed = 28
bul_size = 8.0
max_bul_miss = 10

# Enemies
max_enemy = 5
enemy_speed =0.1 
ENEMY_BASE_RADIUS = 32.0
ENEMY_PULSE_SPEED = 0.07

# Camera (3rd pov)
third_person_orbit = 500.0
ORBIT_Y = 450.0
orbit_y = 45.0

# Game state
lives = 5
score = 0
missed = 0
game_over = False

first_person = False
cheat_mode = False
cheat_cam = False

# Player state on X-Y plane (Z is up; ground at z=0)
player_x = 0.0
player_y = 0.0
player_angle = 0.0   # degrees; 0 -> +X

# Bullets list (x,y,dx,dy)
bullets = []

# Enemies list ( x,y,phase)
enemies = []

random.seed(423)


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)

def wrap_angle_deg(a):  #wrap_angle_deg ensures the angle stays between 0°–360°
    a = a % 360.0
    if a < 0: a += 360.0
    return a

def deg_to_rad(d):
    return d * math.pi / 180.0

def dist2(ax, ay, bx, by):
    dx, dy = ax - bx, ay - by
    return dx*dx + dy*dy


def rand_spawn():
    r = grid - 60
    side = random.choice(['L','R','T','B'])
    if side == 'L':
        return (-r, random.uniform(-r, r))
    if side == 'R':
        return ( r, random.uniform(-r, r))
    if side == 'T':
        return (random.uniform(-r, r), r)
    return (random.uniform(-r, r), -r)

def spawn_enemies():
    enemies.clear()
    for _ in range(max_enemy):
        ex, ey = rand_spawn()
        enemies.append({'x': ex, 'y': ey, 'phase': random.uniform(0, 6.28)})

def reset_game():
    global lives, score, missed, game_over
    global player_x, player_y, player_angle, bullets
    global first_person, cheat_mode, cheat_cam

    lives = 5
    score = 0
    missed = 0
    game_over = False

    player_x = 0.0
    player_y = 0.0
    player_angle = 0.0

    bullets = []
    first_person = False
    cheat_mode = False
    cheat_cam = False

    spawn_enemies()


# --------------------
# Drawing helpers
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height) #Sets up a 2D orthographic projection where coordinates map 1:1 to pixels:

                                    #left = 0, right = width

                                    #bottom = 0, top = height
                                    #So (x, y) is now in screen space with origin at bottom-left.

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for i in text:
        glutBitmapCharacter(font, ord(i))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_grid_and_walls():
    half = grid
    # floor tiles (dynamic)
    glBegin(GL_QUADS)
    for i in range(-half, half, tile):
        for y in range(-half, half, tile):
            if ((i // tile) + (y // tile)) % 2 == 0:
                glColor3f(0.12, 0.15, 0.20)
            else:
                glColor3f(0.16, 0.18, 0.24)
            glVertex3f(i,           y,           0)
            glVertex3f(i+tile, y,           0)
            glVertex3f(i+tile, y+tile, 0)
            glVertex3f(i,           y+tile, 0)
    glEnd()

    # boundary walls drawn as scaled cubes
    wall_thickness = 5.0
    wall_height = 80.0

    def wall(cx, cy, cz, sx, sy, sz):
        glPushMatrix()
        glTranslatef(cx, cy, cz)
        glScalef(sx, sy, sz)
        glColor3f(0.35, 0.35, 0.55)
        glutSolidCube(1.0)
        glPopMatrix()

    wall(0,  half,  wall_height*0.5, (grid*2), wall_thickness, wall_height)
    wall(0, -half,  wall_height*0.5, (grid*2), wall_thickness, wall_height)
    wall( half, 0,  wall_height*0.5, wall_thickness, (grid*2), wall_height)
    wall(-half, 0,  wall_height*0.5, wall_thickness, (grid*2), wall_height)

def draw_player(lie_down=False):
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)
    
    # Rotate full body 90° so model faces +Y
    glRotatef(90, 0, 0, 1)                  #First rotate 90° around Z, so the player “faces forward” along +Y axis.
    glRotatef(player_angle, 0, 0, 1)        #Then rotate by player_angle (player’s direction)
    
    if lie_down:
        glRotatef(90, 0, 1, 0)              #body 90° sideways around Y-axis.

    # Sizes
    p_height = 60
    p_width = 40
    p_depth = 25
    leg_height = 40
    leg_width = 15
    leg_depth = 15
    arm_length = 50
    arm_radius = 5

    # --- Legs ---
    leg_gap = p_width / 2 - leg_width / 2

    # Left leg
    glPushMatrix()
    glTranslatef(-leg_gap, 0, leg_height / 2)
    glColor3f(0.2, 0.2, 0.8)
    glScalef(leg_width, leg_depth, leg_height)
    glutSolidCube(1.0)
    glPopMatrix()

    # Right leg
    glPushMatrix()
    glTranslatef(leg_gap, 0, leg_height / 2)
    glColor3f(0.2, 0.2, 0.8)
    glScalef(leg_width, leg_depth, leg_height)
    glutSolidCube(1.0)
    glPopMatrix()

    # --- Body ---
    glPushMatrix()
    glTranslatef(0, 0, leg_height + p_height / 2)
    glColor3f(0.22, 0.65, 0.9)
    glScalef(p_width, p_depth, p_height)
    glutSolidCube(1.0)
    glPopMatrix()

    # --- Head ---
    glPushMatrix()
    glTranslatef(0, 0, leg_height + p_height + 15)
    glColor3f(0.95, 0.85, 0.6)
    gluSphere(gluNewQuadric(), 15, 20, 20)
    glPopMatrix()

    # --- Arms ---
    shoulder_z = leg_height + p_height - 10 #vertical level of shoulders.
    shoulder_x = p_width / 2 + 2            #horizontal offset to left/right arms.

    # Left arm
    glPushMatrix()
    glTranslatef(-shoulder_x, 0, shoulder_z)                                        # Translate to left shoulder.
    glRotatef(-90, 1, 0, 0)     # Rotate -90° around X so cylinder points forward
    glColor3f(0.9, 0.7, 0.5)     # Draw skin-colored cylinder as arm
    gluCylinder(gluNewQuadric(), arm_radius, arm_radius, arm_length, 12, 12)
    glPopMatrix()

    # Right arm
    glPushMatrix()
    glTranslatef(shoulder_x, 0, shoulder_z)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.9, 0.7, 0.5)
    gluCylinder(gluNewQuadric(), arm_radius, arm_radius, arm_length, 12, 12)
    glPopMatrix()

    # --- Gun ---
    glPushMatrix()
    glTranslatef(shoulder_x, 0, shoulder_z)         #Start at right shoulder.
    glRotatef(-90, 1, 0, 0)                         #Rotate arm-forward direction.
    glTranslatef(0, 0, arm_length)                  #Translate to end of arm (so gun attaches at hand).
    glColor3f(0.9, 0.9, 0.2)
    gluCylinder(gluNewQuadric(), 4, 4, gun_size, 12, 12)
    glPopMatrix()

    # Gun muzzle
    glPushMatrix()
    glTranslatef(shoulder_x, 0, shoulder_z)
    glRotatef(-90, 1, 0, 0)
    glTranslatef(0, 0, arm_length + gun_size)
    glScalef(8, 8, 8)
    glColor3f(1.0, 0.3, 0.3)
    glutSolidCube(1.0)
    glPopMatrix()

    glPopMatrix()

def draw_enemy(ex, ey, phase):
    r = ENEMY_BASE_RADIUS * (0.5 + 0.8 * math.sin(phase))
#     Computes the enemy’s current radius r.

# math.sin(phase) oscillates between -1 and +1.

#0.25 * math.sin(phase) gives values between -0.25 and +0.25.

# So (0.75 + 0.25 * sin(phase)) oscillates between 0.75 - 0.25 = 0.5 and 0.75 + 0.25 = 1.0.

# Thus r varies between 0.5 * ENEMY_BASE_RADIUS and 1.0 * ENEMY_BASE_RADIUS — this produces a pulsing (breathing) size effect as phase changes over time.
    glPushMatrix()
    glTranslatef(ex, ey, 0)
    glColor3f(0.92, 0.25, 0.45)
    gluSphere(gluNewQuadric(), r, 12, 12)

    # second sphere as 'helmet' offset upward
    glTranslatef(0, 0, r * 0.75)
    glColor3f(0.18, 0.18, 0.6)
    gluSphere(gluNewQuadric(), r * 0.6, 12, 12)
    glPopMatrix()

quadric = gluNewQuadric()  # create once

def draw_bullets():
    bul_rad = 5
    bul_length = 5  # longer bullet
    
    for bullet in bullets:      #Loop over every bullet dictionary in the bullets list. Each bullet is expected to have keys like 'x','y','z','dx','dy'.
        glPushMatrix()
        glTranslatef(bullet['x'], bullet['y'], bullet['z'])
        
        # Rotate bullet to align with its velocity (dx, dy)
        angle = math.degrees(math.atan2(bullet['dy'], bullet['dx']))    #atan2(dy, dx) returns the angle in radians between the +X axis and the vector (dx,dy), in the range (-π, π].
        glRotatef(angle, 0, 0, 1)
        
        glColor3f(1, 0, 0)  # red bullet
        gluCylinder(quadric, bul_rad, bul_rad, bul_length, 12, 1)   # 12, 1 are slice/stack tessellation parameters (affect smoothness).
                                                                    #mportant: gluCylinder builds the cylinder along the local +Z axis starting at the origin (base at z=0, top at z=+bul_length).
        glPopMatrix()




# --------------------
# Camera and view
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOVY, aspect_ratio, Z_NEAR, Z_FAR)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
    # Eye position just behind player's shoulders
        px, py = player_x, player_y
        head_height = 100  # leg_height + p_height
        ang = deg_to_rad(player_angle)

        back_offset = -18.0                         #18 units backward along the direction the player is facing.
        eye_x = px + math.cos(ang) * back_offset
        eye_y = py + math.sin(ang) * back_offset    #Using (cos(ang), sin(ang)) gives the forward direction vector, multiplying by -18 moves backward.
        eye_z = head_height + 50.0  # slightly above head

        view_pov = deg_to_rad(player_angle + 180)   #  rotate 180
        center_x = px + math.cos(view_pov) * 300.0  
        center_y = py + math.sin(view_pov) * 300.0
        center_z = head_height 
        gluLookAt(eye_x, eye_y, eye_z,
                center_x, center_y, center_z,
                0, 0, 1)

    else:
        ang = deg_to_rad(orbit_y)
        cam_x = math.cos(ang) * third_person_orbit
        cam_y = math.sin(ang) * third_person_orbit
        cam_z = ORBIT_Y      #Vertical height of the orbiting camera.
        gluLookAt(cam_x, cam_y, cam_z, 0, 0, 0, 0, 0, 1)


# --------------------
def fire_bullet():
    global bullets
    if game_over:
        return

    # Player dimensions
    leg_height = 40
    p_height = 60
    p_width = 40
    arm_length = 50
    shoulder_x = p_width / 2 + 2  
    shoulder_z = leg_height + p_height - 10

    ang = deg_to_rad(player_angle)

  
    shoulder_world_x = player_x + math.cos(ang) * shoulder_x
    shoulder_world_y = player_y + math.sin(ang) * shoulder_x


    total_angle = deg_to_rad(player_angle + 180)  # direction bullet moves
    nozzle_length = arm_length + gun_size

    bul_x = shoulder_world_x + math.cos(total_angle) * nozzle_length
    bul_y = shoulder_world_y + math.sin(total_angle) * nozzle_length
    bul_z = shoulder_z

    # Bullet forward vector
    dx = math.cos(total_angle)
    dy = math.sin(total_angle)

    bullets.append({'x': bul_x, 'y': bul_y, 'z': bul_z, 'dx': dx, 'dy': dy})

def update_bullets():
    global missed, score
    taken = []
    for b in bullets:
        b['x'] += b['dx'] * bul_speed
        b['y'] += b['dy'] * bul_speed


        if abs(b['x']) > grid or abs(b['y']) > grid:
            missed += 1
            continue


        hit = None
        for i, e in enumerate(enemies): #i is the index of the enemy in the list. e is the enemy dictionary (with its x, y,
            if dist2(b['x'], b['y'], e['x'], e['y']) <= (ENEMY_BASE_RADIUS * ENEMY_BASE_RADIUS):    #alculate the squared distance between bullet (b['x'], b['y']) and enemy (e['x'], e['y']).
                hit = i
                break
        if hit is not None:
            score += 1
            ex, ey = rand_spawn()
            enemies[hit]['x'] = ex      #Move the hit enemy to the new location.
            enemies[hit]['y'] = ey
            enemies[hit]['phase'] = 0.0
            continue

        taken.append(b)
    return taken

def update_enemies():
    global lives, game_over
    for e in enemies:   #'x', 'y', 'phase'
        e['phase'] += ENEMY_PULSE_SPEED     #Increment the enemy’s phase value.
        # Move enemy toward player
        vx = player_x - e['x']
        vy = player_y - e['y']
        d = math.hypot(vx, vy)      #d = sqrt(vx*vx + vy*vy)
        if d > 1e-6:
            e['x'] += (vx / d) * enemy_speed
            e['y'] += (vy / d) * enemy_speed

        # Collision with player
        if dist2(e['x'], e['y'], player_x, player_y) <= (ENEMY_BASE_RADIUS * ENEMY_BASE_RADIUS * 0.55):
            if not game_over:
                lives -= 1
                if lives <= 0:
                    lives = 0
                    game_over = True
            # Respawn enemy
            ex, ey = rand_spawn()
            e['x'], e['y'] = ex, ey
            e['phase'] = 0.0


def has_line_of_sight():    #True → at least one enemy is roughly in front of the player (within ±8°).
    # returns True if any enemy within a narrow cone (no obstacles in arena)
    px, py = player_x, player_y
    ang = deg_to_rad(player_angle)  #Convert the player’s facing angle (in degrees) into radians because Python trig functions use radians.
    dirx, diry = math.cos(ang), math.sin(ang)   #together they represent the forward direction in XY plane.
    eye_range = math.cos(deg_to_rad(1.0))  # ±8 degrees cone

    for e in enemies:
        vx = e['x'] - px
        vy = e['y'] - py
        d2 = vx*vx + vy*vy
        if d2 < 1e-6:
            continue
        invd = 1.0 / math.sqrt(d2)
        dot = (vx*invd)*dirx + (vy*invd)*diry      #Unit vector to enemy: (vx/d, vy/d). how aligned the enemy is with the player’s facing direction:
#         dot = 1 → enemy is exactly ahead

# dot = 0 → enemy is 90° to the side

# dot = -1 → enemy is directly behind
        if dot >= eye_range:    #dot >= eye_range means cos(theta) >= cos(8°) → angle ≤ 8°
            return True
    return False


def update_cheat_mode():
    global player_angle, bullets, score
    if not cheat_mode or game_over:
        return
    
    # auto rotation
    player_angle = wrap_angle_deg(player_angle + 2.5)
    
    # auto-fire when line of sight
    if has_line_of_sight():
        if random.random() < 0.25:
            # Instead of normal bullet, spawn cheat bullet
            # Find the first enemy in line of sight
            px, py = player_x, player_y
            ang = deg_to_rad(player_angle)
            dirx, diry = math.cos(ang), math.sin(ang)   #unit vector of the player’s facing direction.
            eye_range = math.cos(deg_to_rad(8.0))
            
            for e in enemies:
                vx, vy = e['x'] - px, e['y'] - py
                d2 = vx*vx + vy*vy
                if d2 < 1e-6:
                    continue
                invd = 1.0 / math.sqrt(d2)
                dot = (vx*invd)*dirx + (vy*invd)*diry
                if dot >= eye_range:
                    # Spawn bullet directly at enemy
                    bullets.append({
                        'x': e['x'],
                        'y': e['y'],
                        'z': 60 + 30,  # shoulder height approx
                        'dx': 0,
                        'dy': 0
                    })
                    # Increase score immediately
                    score += 1
                    
                    # Respawn enemy
                    ex, ey = rand_spawn()
                    e['x'], e['y'] = ex, ey
                    e['phase'] = 0.0
                    break


def keyboardListener(key, x, y):
    global player_x, player_y, player_angle
    global cheat_mode, cheat_cam, first_person
    global bullets, lives, score, missed, game_over

    
    move = deg_to_rad(player_angle - 180)
    next_x, next_y = player_x, player_y

    if key == b'w' and not game_over:
        # forward
        next_x = player_x + math.cos(move) * pl_speed
        next_y = player_y + math.sin(move) * pl_speed
        if -grid + 20 <= next_x <= grid - 20:
            player_x = next_x
        if -grid + 20 <= next_y <= grid - 20:
            player_y = next_y

    elif key == b's' and not game_over:
        # backward
        next_x = player_x - math.cos(move) * pl_speed
        next_y = player_y - math.sin(move) * pl_speed
        if -grid + 20 <= next_x <= grid - 20:
            player_x = next_x
        if -grid + 20 <= next_y <= grid - 20:
            player_y = next_y

    elif key == b'a' and not game_over:
        player_angle = wrap_angle_deg(player_angle + pl_rot_speed)

    elif key == b'd' and not game_over:
        player_angle = wrap_angle_deg(player_angle - pl_rot_speed)

    # Toggle cheat mode with 'c' or 'C'
    elif key == b'c' and not game_over:
        cheat_mode = not cheat_mode

    # Toggle first-person with 'v' or 'V'
    elif key == b'v':
        first_person = not first_person

    # Restart with 'r' or 'R' (works anytime; if game_over -> restart)
    elif key == b'r':
        reset_game()

    # ensure screen updates after key press
    glutPostRedisplay()


def specialKeyListener(key, x, y):
    global ORBIT_Y, orbit_y
    if key == GLUT_KEY_UP:
        ORBIT_Y += 10.0
    if key == GLUT_KEY_DOWN:
        ORBIT_Y -= 10.0
        ORBIT_Y = clamp(ORBIT_Y, 80.0, 1400.0)
    if key == GLUT_KEY_LEFT:
        orbit_y = wrap_angle_deg(orbit_y + 2.5)
    if key == GLUT_KEY_RIGHT:
        orbit_y = wrap_angle_deg(orbit_y - 2.5)


def mouseListener(button, state, x, y):
    global first_person
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not game_over:
        fire_bullet()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        # right click also toggles first-person
        first_person = not first_person


def idle():
    global bullets, game_over
    if not game_over:
        bullets = update_bullets()
        update_enemies()
        update_cheat_mode()
        # check missed bullets limit -> game over
        if missed >= max_bul_miss:
            game_over = True
    glutPostRedisplay()


# --------------------
# HUD + render
def draw():
    draw_text(10, height - 80,
              f"Player life remaining: {lives}")   
    draw_text(10, height - 100, f"Game score: {score}")   
    draw_text(10, height - 120, f"Bullets missed: {missed}/{max_bul_miss}")
    if game_over:
        draw_text(width // 2 - 120, height // 2 + 10, "GAME OVER  —  Press R to Restart")


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, width, height)

    setupCamera()

    draw_grid_and_walls()

    for e in enemies:
        draw_enemy(e['x'], e['y'], e['phase'])

    # for b in bullets:
    #     draw_bullet(b['x'], b['y'])

    draw_bullets()


   


    draw_player(lie_down=game_over)

    draw()

    glutSwapBuffers()


# --------------------
# Main
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(width, height)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - 3D OpenGL Assignment")

    glEnable(GL_DEPTH_TEST)

    reset_game()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


main()
