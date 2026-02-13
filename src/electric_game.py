from vpython import *

# ==========================================
# 1. SCENE SETUP
# ==========================================
scene.title = "<b>3D Electric Field Puzzle</b><br>Drag the Red (-) and Blue (+) charges. Notice how the background field changes!"
scene.width = 900
scene.height = 600
scene.background = color.gray(0.1)

k_coulomb = 15.0  
dt = 0.01         

# ==========================================
# 2. GAME ENTITIES
# ==========================================
test_charge = sphere(pos=vector(-8, 0, 0), radius=0.3, color=color.cyan, make_trail=True, trail_type="points", interval=10)
test_charge.q = 1.0       
test_charge.m = 1.0       
test_charge.v = vector(2, 0.5, 0) 

charge_1 = sphere(pos=vector(0, 2, 0), radius=0.5, color=color.red)
charge_1.q = -2.0         
charge_1.draggable = True 

charge_2 = sphere(pos=vector(0, -2, 0), radius=0.5, color=color.blue)
charge_2.q = 2.0          
charge_2.draggable = True

sources = [charge_1, charge_2]

reward_1 = sphere(pos=vector(6, 4, 0), radius=0.4, color=color.yellow, emissive=True)
reward_2 = sphere(pos=vector(6, -4, 0), radius=0.4, color=color.yellow, emissive=True)
rewards = [reward_1, reward_2]

# ==========================================
# 3. VECTOR FIELD GRID (NEW)
# ==========================================
# Create a grid of arrows in the background (z = -1)
field_arrows = []
for x in range(-9, 10, 2):
    for y in range(-6, 7, 2):
        arr = arrow(pos=vector(x, y, -1), axis=vector(0,0,0), shaftwidth=0.08)
        field_arrows.append(arr)

# ==========================================
# 4. USER CONTROLS (DRAG & DROP)
# ==========================================
drag_entity = None

def grab(evt):
    global drag_entity
    obj = scene.mouse.pick
    if obj and hasattr(obj, 'draggable') and obj.draggable:
        drag_entity = obj

def move(evt):
    global drag_entity
    if drag_entity:
        new_pos = scene.mouse.project(normal=vector(0,0,1))
        if new_pos:
            drag_entity.pos = new_pos

def drop(evt):
    global drag_entity
    drag_entity = None

scene.bind('mousedown', grab)
scene.bind('mousemove', move)
scene.bind('mouseup', drop)

# ==========================================
# 5. MAIN PHYSICS LOOP
# ==========================================
score = 0
label_score = label(pos=vector(-7, 6, 0), text=f'Score: {score}/2', box=False, height=20)

while True:
    rate(100) 
    
    # --- Update the Background Electric Field ---
    for arr in field_arrows:
        E_total = vector(0, 0, 0)
        
        for source in sources:
            r_vec = arr.pos - source.pos
            dist = mag(r_vec)
            if dist > 0.5: # Prevent infinite math near the centers
                # Electric Field equation (E = k * q / r^2)
                E_mag = (k_coulomb * source.q) / (dist**2)
                E_total += E_mag * norm(r_vec)
                
        E_magnitude = mag(E_total)
        
        if E_magnitude > 0:
            # 1. Set Arrow Direction and limit maximum length
            arr.axis = norm(E_total) * min(E_magnitude * 0.15, 1.2)
            
            # 2. Set Arrow Color (Blue for weak, Red for strong)
            # We normalize the magnitude between 0 and 1 for the color scale
            color_intensity = min(E_magnitude / 15.0, 1.0)
            # RGB vector: Red increases with intensity, Blue decreases
            arr.color = vector(color_intensity, 0.2, 1.0 - color_intensity)

    # --- Update the Test Charge Physics ---
    F_total = vector(0, 0, 0)
    for source in sources:
        r_vec = test_charge.pos - source.pos 
        distance = mag(r_vec)
        if distance > 0.6:
            force_mag = (k_coulomb * test_charge.q * source.q) / (distance**2)
            F_total += force_mag * norm(r_vec)
            
    acceleration = F_total / test_charge.m
    test_charge.v += acceleration * dt
    test_charge.pos += test_charge.v * dt
    
    # --- Gameplay Logic ---
    if mag(test_charge.pos) > 15:
        test_charge.pos = vector(-8, 0, 0)
        test_charge.v = vector(2, 0.5, 0)
        test_charge.clear_trail()
        
    for r in rewards:
        if r.visible and mag(test_charge.pos - r.pos) < (test_charge.radius + r.radius):
            r.visible = False 
            score += 1
            label_score.text = f'Score: {score}/2'
            
    if score == len(rewards):
        label_score.text = 'YOU WIN!'
        test_charge.v = vector(0,0,0)
