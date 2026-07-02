import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-4
BALL_RADIUS = 0.5
OBSTACLE_RADIUS = 2.0
OBSTACLE_CENTER = chrono.ChVector3d(2.9, 0, 2.9)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class CircularObstacle:
    def __init__(self, radius, center):
        self.radius = radius
        self.center = center

    def AddVisualization(self, body):
        shape = chrono.ChVisualShapeCylinder(self.radius, 1.1)
        shape.SetColor(color(0.65, 0.32, 0.08))
        body.AddVisualShape(shape, chrono.ChFramed(self.center + vec(0, 0.55, 0), chrono.QuatFromAngleX(chrono.CH_PI_2)))


class CustomObstacleCollision(chrono.CustomCollisionCallback):
    def __init__(self, ball, ground, ball_mat, obstacle_mat, ball_radius, obstacle):
        super().__init__()
        self.ball = ball
        self.ground = ground
        self.ball_mat = ball_mat
        self.obstacle_mat = obstacle_mat
        self.ball_radius = ball_radius
        self.obstacle_radius = obstacle.radius
        self.obstacle_center = obstacle.center
        self.hit_count = 0
        self.min_gap = 1.0e9

    def ResetStats(self):
        self.hit_count = 0
        self.min_gap = 1.0e9

    def OnCustomCollision(self, system):
        r_sum = self.ball_radius + self.obstacle_radius
        b_pos = self.ball.GetPos()
        b_center = vec(b_pos.x, 0.0, b_pos.z)
        o_center = vec(self.obstacle_center.x, 0.0, self.obstacle_center.z)
        delta = o_center - b_center
        dist = math.sqrt(delta.Length2())
        gap = dist - r_sum
        self.min_gap = min(self.min_gap, gap)
        if gap >= 0:
            return
        if dist < 1.0e-12:
            normal = vec(1, 0, 0)
        else:
            normal = delta / dist
        pt_ball = b_center + normal * self.ball_radius
        pt_obst = o_center - normal * self.obstacle_radius
        contact = chrono.ChCollisionInfo()
        contact.modelA = self.ball.GetCollisionModel()
        contact.modelB = self.ground.GetCollisionModel()
        contact.shapeA = None
        contact.shapeB = None
        contact.vN = vec(normal.x, 0.0, normal.z)
        contact.vpA = vec(pt_ball.x, b_pos.y, pt_ball.z)
        contact.vpB = vec(pt_obst.x, b_pos.y, pt_obst.z)
        contact.distance = gap
        system.GetContactContainer().AddContact(contact, self.ball_mat, self.obstacle_mat)
        self.hit_count += 1


def add_wall(ground, mat, size, pos):
    ground.AddCollisionShape(chrono.ChCollisionShapeBox(mat, size.x, size.y, size.z), chrono.ChFramed(pos, chrono.QUNIT))
    shape = chrono.ChVisualShapeBox(size)
    shape.SetColor(color(0.34, 0.38, 0.50))
    ground.AddVisualShape(shape, chrono.ChFramed(pos))


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.8, 0))

    ground_mat = chrono.ChContactMaterialSMC()
    ground_mat.SetRestitution(0.9)
    ground_mat.SetFriction(0.4)
    ball_mat = chrono.ChContactMaterialSMC()
    ball_mat.SetRestitution(0.9)
    ball_mat.SetFriction(0.5)
    obstacle_mat = chrono.ChContactMaterialSMC()
    obstacle_mat.SetRestitution(0.9)
    obstacle_mat.SetFriction(0.4)

    ground = chrono.ChBody()
    ground.SetName("container with custom cylindrical obstacle")
    ground.SetFixed(True)
    ground.EnableCollision(True)
    system.AddBody(ground)
    add_wall(ground, ground_mat, vec(10, 2, 10), vec(0, -1, 0))
    add_wall(ground, ground_mat, vec(0.2, 2, 10.2), vec(-5, 0, 0))
    add_wall(ground, ground_mat, vec(0.2, 2, 10.2), vec(5, 0, 0))
    add_wall(ground, ground_mat, vec(10.2, 2, 0.2), vec(0, 0, -5))
    add_wall(ground, ground_mat, vec(10.2, 2, 0.2), vec(0, 0, 5))

    obstacle = CircularObstacle(OBSTACLE_RADIUS, OBSTACLE_CENTER)
    obstacle.AddVisualization(ground)

    ball = chrono.ChBody()
    ball.SetName("custom-collision ball")
    ball.SetMass(10.0)
    comp = 4.0 * BALL_RADIUS * BALL_RADIUS
    ball.SetInertiaXX(vec(comp, comp, comp))
    ball.SetPos(vec(1.0, 1.2 * BALL_RADIUS, 1.0))
    ball.SetPosDt(vec(5, 0, 5))
    ball.EnableCollision(True)
    ball.AddCollisionShape(chrono.ChCollisionShapeSphere(ball_mat, BALL_RADIUS))
    shape = chrono.ChVisualShapeSphere(BALL_RADIUS)
    shape.SetColor(color(0.10, 0.35, 0.90))
    ball.AddVisualShape(shape)
    system.AddBody(ball)

    callback = CustomObstacleCollision(ball, ground, ball_mat, obstacle_mat, BALL_RADIUS, obstacle)
    system.RegisterCustomCollisionCallback(callback)
    return system, {"ground": ground, "ball": ball, "callback": callback, "obstacle": obstacle}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    total_custom_hits = 0
    min_gap = 1.0e9
    while system.GetChTime() < duration - 1e-14:
        items["callback"].ResetStats()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        total_custom_hits += items["callback"].hit_count
        min_gap = min(min_gap, items["callback"].min_gap)

    ball = items["ball"]
    print(
        f"t={system.GetChTime():.4f} ball_pos=({ball.GetPos().x:+.6f},{ball.GetPos().y:+.6f},{ball.GetPos().z:+.6f}) "
        f"ball_speed={norm(ball.GetPosDt()):+.6f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"custom_hits={total_custom_hits} min_obstacle_gap={min_gap:+.6f} "
        f"obstacle=(center {OBSTACLE_CENTER.x:+.2f},{OBSTACLE_CENTER.z:+.2f}, radius {OBSTACLE_RADIUS:.1f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono custom collision obstacle")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(8, 8, -6), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        items["callback"].ResetStats()
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
