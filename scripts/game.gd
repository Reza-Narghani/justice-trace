extends Node3D

const SAVE_PATH = "user://justice_trace_save.json"
const AREAS = [
    ["میدان شهر",Vector3(0,0,0),"square"],
    ["بازار سنتی",Vector3(62,0,0),"bazaar"],
    ["باغ دوستی",Vector3(0,0,62),"garden"],
    ["خانه دانش",Vector3(-62,0,0),"library"],
    ["مرکز اجتماعی",Vector3(0,0,-62),"community"],
    ["رصدخانه",Vector3(62,0,62),"observatory"]
]
const MISSIONS = [
 {"id":"fair","title":"انصاف در معامله","intro":"مشتری می‌گوید کیفیت کالا با توضیح فروشنده یکسان نیست. پیش از تصمیم، حرف هر دو را بشنو.","choices":["گفت‌وگو و بررسی کالا","شفاف‌سازی قیمت و کیفیت","قضاوت فوری به نفع یک طرف"],"feedback":["با شنیدن هر دو دیدگاه، اختلاف روشن‌تر شد.","شفافیت به تصمیم منصفانه‌تر کمک کرد.","قضاوت عجولانه اعتماد را کمتر کرد."],"scores":[[2,3,1,1],[1,3,2,1],[-1,-2,-1,-1]]},
 {"id":"family","title":"همراهی با یک خانواده","intro":"خانواده‌ای برای تعمیر فضای مشترک به کمک نیاز دارد و می‌خواهد در تصمیم‌گیری سهم داشته باشد.","choices":["پرسیدن نیاز واقعی و برنامه‌ریزی مشترک","کمک بدون مشورت","تقسیم کار با همسایه‌ها"],"feedback":["خانواده در تصمیم‌گیری نقش داشت.","کمک بدون مشورت ممکن است نیاز واقعی را نادیده بگیرد.","تقسیم مسئولیت همکاری پایدارتری ساخت."],"scores":[[3,1,2,2],[1,0,0,0],[2,2,3,3]]},
 {"id":"neighbors","title":"همکاری محله","intro":"ساکنان درباره استفاده از فضای سبز و آب اختلاف نظر دارند. راه‌حل باید عملی و منصفانه باشد.","choices":["شنیدن پیشنهادها و برنامه نوبتی","واگذاری تصمیم به یک نفر","آزمایش برنامه و ارزیابی نتیجه"],"feedback":["صداهای بیشتری شنیده شدند.","تمرکز تصمیم در دست یک نفر ممکن است ناعادلانه باشد.","آزمایش و ارزیابی راه‌حل را قابل اصلاح کرد."],"scores":[[2,2,2,3],[0,-1,0,-2],[2,2,3,2]]}
]
var scores={"همدلی":0,"عدالت":0,"مسئولیت":0,"همکاری":0}
var completed=[]
var player
var pivot
var cam
var companion
var hud
var status
var prompt
var panel
var dialog
var choices
var pause_panel
var active_mission=-1
var nearby=null
var dialog_open=false
var paused=false
var clock=0.0

func _ready():
    build_world()
    build_player()
    build_ui()
    load_save()
    Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func _process(delta):
    clock+=delta
    if companion and player:
        companion.global_position=player.global_position+Vector3(0,2.0+sin(clock*2.0)*0.12,0.65)
        companion.rotate_y(delta*0.5)
    if player and not dialog_open and not paused:
        find_npc()
    status.text="همدلی %d   عدالت %d   مسئولیت %d   همکاری %d"%[scores["همدلی"],scores["عدالت"],scores["مسئولیت"],scores["همکاری"]]

func _unhandled_input(e):
    if e.is_action_pressed("ui_cancel"): toggle_pause()
    if e.is_action_pressed("interact") and nearby and not dialog_open and not paused: interact(nearby)
    if e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED and not dialog_open and not paused:
        pivot.rotate_y(-e.relative.x*0.003)
        cam.rotation.x=clamp(cam.rotation.x-e.relative.y*0.003,-0.7,0.2)

func _physics_process(delta):
    if not player or dialog_open or paused:return
    var v=Input.get_vector("ui_left","ui_right","ui_up","ui_down")
    var dir=(pivot.global_basis.x*v.x-pivot.global_basis.z*v.y).normalized()
    var speed=8.0 if Input.is_key_pressed(KEY_SHIFT) else 5.0
    player.velocity.x=move_toward(player.velocity.x,dir.x*speed,20*delta)
    player.velocity.z=move_toward(player.velocity.z,dir.z*speed,20*delta)
    if not player.is_on_floor():player.velocity.y-=22*delta
    elif Input.is_key_pressed(KEY_SPACE) and Input.is_action_just_pressed("ui_accept"):player.velocity.y=7
    if dir.length()>0.1:player.rotation.y=lerp_angle(player.rotation.y,atan2(-dir.x,-dir.z),10*delta)
    player.move_and_slide()

func mat(c):
    var m=StandardMaterial3D.new()
    m.albedo_color=c
    m.roughness=0.85
    return m

func box(n,p,s,c,parent=null):
    var x=MeshInstance3D.new()
    x.name=n
    var m=BoxMesh.new();m.size=s;x.mesh=m
    x.position=p;x.material_override=mat(c)
    (parent if parent else self).add_child(x)
    return x

func sphere(n,p,s,c,parent=null):
    var x=MeshInstance3D.new()
    x.name=n
    var m=SphereMesh.new();m.radius=0.5;m.height=1;x.mesh=m
    x.scale=s*2;x.position=p;x.material_override=mat(c)
    (parent if parent else self).add_child(x)
    return x

func cylinder(n,p,r,h,c,parent=null):
    var x=MeshInstance3D.new()
    x.name=n
    var m=CylinderMesh.new();m.top_radius=r;m.bottom_radius=r;m.height=h;x.mesh=m
    x.position=p;x.material_override=mat(c)
    (parent if parent else self).add_child(x)
    return x

func build_world():
    var we=WorldEnvironment.new()
    var env=Environment.new()
    env.background_mode=Environment.BG_SKY
    env.sky=Sky.new();env.sky.sky_material=ProceduralSkyMaterial.new()
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color("#b9c9d7");env.ambient_light_energy=0.8
    we.environment=env;add_child(we)
    var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-48,-30,0);sun.shadow_enabled=true;add_child(sun)
    box("CityGround",Vector3(0,-0.6,0),Vector3(250,1,250),Color("#cbb58e"))
    for a in AREAS: build_area(a)
    # roads linking the districts
    for p in [Vector3(31,-0.1,0),Vector3(-31,-0.1,0),Vector3(0,-0.1,31),Vector3(0,-0.1,-31),Vector3(31,-0.1,31)]:
        box("ConnectingRoad",p,Vector3(5,0.12,44),Color("#b99d79"))

func build_area(a):
    var p=a[1];var kind=a[2]
    box("District",p+Vector3(0,-0.05,0),Vector3(42,0.2,42),Color("#ddc9a7"))
    box("CrossPath",p+Vector3(0,0.08,0),Vector3(7,0.1,42),Color("#b99d79"))
    box("MainPath",p+Vector3(0,0.08,0),Vector3(42,0.1,7),Color("#b99d79"))
    label3d(a[0],p+Vector3(0,6,-18))
    match kind:
        "square":
            building(p+Vector3(-14,0,-13),Color("#e7d4b5"),true)
            building(p+Vector3(14,0,-13),Color("#d8c09c"),false)
            fountain(p);trees(p,9,18)
            npc(p+Vector3(7,0,7),"راهنما","به شهر همدل خوش آمدی. در شهر بگرد و با مردم گفت‌وگو کن.",-1)
        "bazaar":
            for i in range(5):
                shop(p+Vector3(-16+i*8,0,-10),i)
                shop(p+Vector3(-16+i*8,0,10),i+2)
            npc(p+Vector3(3,0,2),"بازرگان",MISSIONS[0].intro,0)
            npc(p+Vector3(-8,0,-3),"مشتری","من درباره کیفیت کالایی که خریده‌ام پرسشی دارم.",0)
        "garden":
            fountain(p);trees(p,16,18)
            box("Bridge",p+Vector3(0,0.35,0),Vector3(14,0.35,2),Color("#8d684b"))
            npc(p+Vector3(4,0,5),"باغبان",MISSIONS[2].intro,2)
        "library":
            building(p+Vector3(0,0,-9),Color("#d8c5a4"),true)
            for i in range(5):box("Bookshelf",p+Vector3(-12+i*6,2,-3),Vector3(1.8,4,0.5),Color("#704b36"))
            npc(p+Vector3(2,0,4),"کتابدار","دانش به تصمیم بهتر کمک می‌کند.",-1)
        "community":
            building(p+Vector3(-10,0,-9),Color("#d9c7ad"),false)
            building(p+Vector3(11,0,-9),Color("#e8d8bd"),false)
            trees(p,6,17);npc(p+Vector3(2,0,3),"همسایه",MISSIONS[1].intro,1)
        "observatory":
            building(p+Vector3(0,0,-9),Color("#c8b99f"),true)
            sphere("ObservatoryDome",p+Vector3(0,6,-9),Vector3(5,2,5),Color("#267b83"))
            cylinder("Telescope",p+Vector3(0,1.8,-2),0.25,3.5,Color("#d4b36d"))
            trees(p,4,17);npc(p+Vector3(4,0,3),"ستاره‌شناس","هر پرسش خوب دریچه‌ای به کشف تازه است.",-1)

func building(p,c,dome):
    box("Building",p+Vector3(0,3,0),Vector3(13,6,9),c)
    box("Facade",p+Vector3(0,2.2,4.6),Vector3(10,4.4,0.2),Color("#f1dfc1"))
    for x in [-3,0,3]:box("Door",p+Vector3(x,1.3,4.75),Vector3(1.2,2.6,0.12),Color("#76503a"))
    box("RoofTrim",p+Vector3(0,6.1,0),Vector3(13.5,0.25,9.5),Color("#b78d57"))
    if dome:sphere("TurquoiseDome",p+Vector3(0,6.5,0),Vector3(4.5,1.8,4.5),Color("#287f83"))

func shop(p,i):
    var colors=[Color("#b95f45"),Color("#247f85"),Color("#d19a45"),Color("#6b699c"),Color("#67834f")]
    box("Shop",p+Vector3(0,2,0),Vector3(6.5,4,5),Color("#ddc8a7"))
    box("Awning",p+Vector3(0,3.6,3),Vector3(7,0.5,2),colors[i%5])
    box("Counter",p+Vector3(0,0.8,3),Vector3(4.5,1.2,0.8),Color("#76503a"))
    for j in range(4):sphere("Goods",p+Vector3(-1.4+j*0.9,1.6,3),Vector3(0.25,0.3,0.25),colors[(i+j)%5])

func fountain(p):
    cylinder("FountainRim",p+Vector3(0,0.25,0),5,0.5,Color("#d4c5aa"))
    cylinder("Water",p+Vector3(0,0.53,0),4.4,0.12,Color("#48b8c8"))
    cylinder("FountainColumn",p+Vector3(0,1,0),0.4,1.1,Color("#e7d8bd"))
    for i in range(8):
        var a=TAU*i/8
        sphere("WaterAccent",p+Vector3(cos(a)*1.4,1.4,sin(a)*1.4),Vector3(0.14,0.25,0.14),Color("#a8f4f5"))

func trees(p,count,radius):
    for i in range(count):
        var a=TAU*i/count;var q=p+Vector3(cos(a)*radius,0,sin(a)*radius)
        cylinder("TreeTrunk",q+Vector3(0,1.1,0),0.28,2.2,Color("#76503a"))
        sphere("TreeCanopy",q+Vector3(0,3,0),Vector3(1.25,1.35,1.25),Color("#4d8a55"))

func npc(p,title,line,mission):
    var n=Node3D.new();n.position=p;n.set_meta("title",title);n.set_meta("line",line);n.set_meta("mission",mission);add_child(n)
    cylinder("NPCBody",Vector3(0,0.8,0),0.32,1.1,Color("#477d80"),n)
    sphere("NPCHead",Vector3(0,1.55,0),Vector3(0.31,0.35,0.3),Color("#d69b76"),n)
    sphere("NPCHair",Vector3(0,1.78,-0.03),Vector3(0.32,0.16,0.3),Color("#47342c"),n)

func label3d(t,p):
    var l=Label3D.new();l.text=t;l.position=p;l.font_size=48;l.billboard=BaseMaterial3D.BILLBOARD_ENABLED;l.modulate=Color("#fff1d4");add_child(l)

func build_player():
    player=CharacterBody3D.new();player.position=Vector3(0,0.1,13);add_child(player)
    var cs=CollisionShape3D.new();var sh=CapsuleShape3D.new();sh.radius=0.4;sh.height=1.8;cs.shape=sh;cs.position.y=0.9;player.add_child(cs)
    # Stylized avatar with separate clothing, face, scarf/hair and shoes.
    cylinder("RayaCoat",Vector3(0,0.95,0),0.34,0.9,Color("#684ca0"),player)
    sphere("RayaFace",Vector3(0,1.7,0),Vector3(0.32,0.38,0.3),Color("#d99b72"),player)
    sphere("RayaScarf",Vector3(0,1.82,-0.04),Vector3(0.39,0.42,0.36),Color("#168ba4"),player)
    box("ScarfTail",Vector3(0,1.43,0.22),Vector3(0.34,0.62,0.12),Color("#168ba4"),player)
    for x in [-0.12,0.12]:sphere("Eye",Vector3(x,1.73,0.27),Vector3(0.04,0.05,0.03),Color("#30231e"),player)
    for x in [-0.16,0.16]:
        box("TrouserLeg",Vector3(x,0.34,0),Vector3(0.17,0.58,0.19),Color("#34485a"),player)
        box("Shoe",Vector3(x,0.08,0.08),Vector3(0.2,0.12,0.32),Color("#423a35"),player)
    pivot=Node3D.new();pivot.position=Vector3(0,1.5,0);player.add_child(pivot)
    cam=Camera3D.new();cam.position=Vector3(0,1,6.8);cam.rotation.x=-0.12;cam.current=true;pivot.add_child(cam)
    companion=Node3D.new();add_child(companion)
    sphere("Neshan",Vector3.ZERO,Vector3(0.45,0.45,0.45),Color("#63e4f2"),companion)
    sphere("NeshanFace",Vector3(0,0,0.34),Vector3(0.24,0.22,0.12),Color("#d8ffff"),companion)
    for x in [-0.1,0.1]:sphere("NeshanEye",Vector3(x,0.04,0.45),Vector3(0.04,0.06,0.03),Color("#17445c"),companion)

func find_npc():
    nearby=null;var best=3.8
    for n in get_children():
        if n.has_meta("title"):
            var d=player.global_position.distance_to(n.global_position)
            if d<best:best=d;nearby=n
    prompt.visible=nearby!=null
    if nearby:prompt.text="برای گفتگو با %s کلید E را بزن"%nearby.get_meta("title")

func interact(n):
    var m=int(n.get_meta("mission"))
    if m<0:show_dialog(str(n.get_meta("line")),["ادامه"],-1);return
    if completed.has(MISSIONS[m].id):show_dialog("این مأموریت قبلاً انجام شده است.",["بازگشت"],-1);return
    active_mission=m;show_dialog(MISSIONS[m].intro,MISSIONS[m].choices,m)

func show_dialog(line,opts,mission):
    dialog_open=true;prompt.hide();panel.show();dialog.text=line
    for child in choices.get_children():child.queue_free()
    for i in range(opts.size()):
        var b=Button.new();b.text=opts[i];b.custom_minimum_size=Vector2(0,44)
        b.pressed.connect(choice.bind(i if mission>=0 else -1))
        choices.add_child(b)
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func choice(i):
    if active_mission>=0 and i>=0:
        var m=MISSIONS[active_mission];var vals=m.scores[i];var keys=["همدلی","عدالت","مسئولیت","همکاری"]
        for j in range(4):scores[keys[j]]+=vals[j]
        completed.append(m.id);var result=m.feedback[i];active_mission=-1;save_game()
        show_dialog(result,["ادامه"],-1);return
    panel.hide();dialog_open=false;Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func build_ui():
    hud=CanvasLayer.new();add_child(hud)
    var root=Control.new();root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);hud.add_child(root)
    var top=PanelContainer.new();top.position=Vector2(18,18);top.custom_minimum_size=Vector2(520,54);root.add_child(top)
    status=Label.new();status.add_theme_font_size_override("font_size",19);top.add_child(status)
    var title=Label.new();title.text="ردپای عدالت  |  شهر همدل";title.position=Vector2(930,18);title.add_theme_font_size_override("font_size",24);root.add_child(title)
    prompt=Label.new();prompt.position=Vector2(20,640);prompt.add_theme_font_size_override("font_size",22);root.add_child(prompt)
    var help=Label.new();help.text="WASD حرکت | Shift دویدن | Space پرش | ماوس دوربین | E تعامل | Esc مکث";help.position=Vector2(20,690);root.add_child(help)
    panel=PanelContainer.new();panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM);panel.position=Vector2(-360,-250);panel.custom_minimum_size=Vector2(720,235);panel.hide();root.add_child(panel)
    var col=VBoxContainer.new();panel.add_child(col)
    dialog=Label.new();dialog.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;dialog.custom_minimum_size=Vector2(680,80);dialog.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;dialog.add_theme_font_size_override("font_size",20);col.add_child(dialog)
    choices=VBoxContainer.new();col.add_child(choices)
    pause_panel=PanelContainer.new();pause_panel.set_anchors_preset(Control.PRESET_CENTER);pause_panel.position=Vector2(-150,-100);pause_panel.custom_minimum_size=Vector2(300,200);pause_panel.hide();root.add_child(pause_panel)
    var pc=VBoxContainer.new();pause_panel.add_child(pc)
    var pl=Label.new();pl.text="بازی متوقف شد";pl.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;pc.add_child(pl)
    var resume=Button.new();resume.text="ادامه بازی";resume.pressed.connect(toggle_pause);pc.add_child(resume)
    var save=Button.new();save.text="ذخیره پیشرفت";save.pressed.connect(save_game);pc.add_child(save)

func toggle_pause():
    if dialog_open:return
    paused=not paused;get_tree().paused=paused;pause_panel.visible=paused
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE if paused else Input.MOUSE_MODE_CAPTURED

func save_game():
    var f=FileAccess.open(SAVE_PATH,FileAccess.WRITE)
    if f:f.store_string(JSON.stringify({"scores":scores,"completed":completed}));f.close()

func load_save():
    if not FileAccess.file_exists(SAVE_PATH):return
    var f=FileAccess.open(SAVE_PATH,FileAccess.READ)
    if not f:return
    var data=JSON.parse_string(f.get_as_text());f.close()
    if typeof(data)==TYPE_DICTIONARY:
        if typeof(data.get("scores"))==TYPE_DICTIONARY:
            for k in scores:scores[k]=int(data.scores.get(k,0))
        if typeof(data.get("completed"))==TYPE_ARRAY:completed=data.completed
