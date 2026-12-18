import pyxel
from pyxel.cube import Camera, Mat4, Mesh, Node, Vec3

SIZE = 320
FPS = 30

class Floor(Node):
    def __init__(self):
        super().__init__()
        self.wood = pyxel.Image.from_image("assets/wood.png")

    def on_draw(self):
        self.shaded(False)
        uv = ((0, 0), (1, 0), (0, 1), (1, 1))
        flat = Mat4.from_euler(Vec3(-90, 0, 0))
        self.plane(flat, self.wood, uv, 64, 64)
        self.elli(Mat4.from_translation(Vec3(0, 0.05, 0)) * flat, 16, 7, 16)

class App():
    def __init__(self):
        pyxel.init(SIZE, SIZE, title="Gingerbread", fps=FPS)
        pyxel.colors[:] = list(pyxel.colors) + [
            0x784333, 0xA75B38, 0xBD855E, 0xD89969, 0xE9B882
        ]

        # 舞台とカメラ
        self.scene = Node()
        self.scene.camera = Camera()
        self.scene.camera.ortho_size = 42
        self.scene.add_child(Floor())
        self.angle = 0

        # GLBからクッキーとモーションを読み込む
        mesh = Mesh.from_glb("assets/gingerbread.glb", fps=FPS)
        self.cookie = Node.from_mesh(mesh)
        self.scene.add_child(self.cookie)

        self.motions = {}
        for motion in mesh.motions:
            self.motions[motion.name] = motion

        self.name = "idle"
        self.frame = 0

        pyxel.run(self.update, self.draw)

    def update(self):
        # 数字キーでモーションを選び、先頭から再生
        for key, action in [
            (pyxel.KEY_1, "idle"),
            (pyxel.KEY_2, "walk"),
            (pyxel.KEY_3, "jump"),
            (pyxel.KEY_4, "spin"),
        ]:
            if pyxel.btnp(key):
                self.name = action
                self.frame = 0

        # ジャンプと回転は一度だけ。ほかは繰り返す
        if self.frame >= self.motions[self.name].length:
            if self.name in ("jump", "spin"):
                self.name = "idle"
            self.frame = 0

        self.cookie.apply_motion(self.motions[self.name], self.frame)
        self.frame += 1

        # 顔がある−Z側からスタート。左右キーで一周できる
        if pyxel.btn(pyxel.KEY_LEFT):
            self.angle -= 3
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.angle += 3

        x = 70 * pyxel.sin(self.angle)
        z = -70 * pyxel.cos(self.angle)
        self.scene.camera.transform = Mat4.look_at(Vec3(x, 37, z), Vec3(0, 15, 0))
        self.scene.update()

    def draw(self):
        pyxel.cls(1)
        self.scene.draw(0, 0, SIZE, SIZE)
        pyxel.text(10, 9, "1 IDLE   2 WALK   3 JUMP   4 SPIN", 7)
        pyxel.text(240, 9, "LEFT/RIGHT CAMERA", 6)
        pyxel.rect(0, 300, SIZE, 20, 1)
        pyxel.text(10, 307, "MOTION: " + self.name, 10)

App()
