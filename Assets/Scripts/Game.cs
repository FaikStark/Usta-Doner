using UnityEngine;

namespace UstaDoner
{
    public class Game : MonoBehaviour
    {
        public const float DaySeconds = 23 * 60f;      // 08:00 - 23:00
        public const int MaxDoner = 3, MaxDrink = 3;

        public SaveData data;
        public World world;
        public UI ui;
        public bool Running { get; private set; }

        // Gun ici
        public float clock;
        public int revenue, tips, expense, missed, served;
        public int doner, cooked = 4;
        public int[] drinks = new int[3];
        public bool hasJar;

        Transform stage, view;
        Person chef;
        Carried carried;
        public Vehicle Driving { get; private set; }
        public bool InMenu { get; private set; }
        float yaw, pitch = 18, lookIdle, menuTime, lookPitch;
        bool midDay; // gun baslamis, menuden donulebilir
        float spawnIn, cookTimer, cutTimer = -1;
        AudioSource audioSource, street, motor;
        Station near;

        void Start()
        {
            Settings.Apply();
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            audioSource = gameObject.AddComponent<AudioSource>();
            gameObject.AddComponent<AudioListener>();
            street = Loop("sokak", 0.35f);
            motor = Loop("motor", 0f);

            var cam = new GameObject("Kamera").AddComponent<Camera>();
            cam.tag = "MainCamera";
            cam.fieldOfView = 45;
            cam.nearClipPlane = 0.08f;
            cam.farClipPlane = 220;
            cam.clearFlags = CameraClearFlags.Skybox;
            RenderSettings.skybox = new Material(Shader.Find("UstaDoner/Gok"));
            view = cam.transform;
            var sun = new GameObject("Gunes").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = Art.Hex("#FFF1D6");
            sun.transform.rotation = Quaternion.Euler(46, -26, 0);
            sun.intensity = 1.05f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 0.55f;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.78f, 0.86f, 0.93f);
            RenderSettings.fogStartDistance = 45;
            RenderSettings.fogEndDistance = 190;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.72f, 0.75f, 0.82f);
            RenderSettings.ambientEquatorColor = new Color(0.6f, 0.55f, 0.5f);
            RenderSettings.ambientGroundColor = new Color(0.35f, 0.3f, 0.26f);

            data = SaveData.Load();
            ui = gameObject.AddComponent<UI>();
            ui.Build(this);
            BuildStage();
            DynamicGI.UpdateEnvironment();
            ShowMenu();
        }

        AudioSource Loop(string sound, float volume)
        {
            var a = gameObject.AddComponent<AudioSource>();
            a.clip = Sfx.Get(sound);
            a.loop = true;
            a.volume = volume;
            a.Play();
            return a;
        }

        public void ShowMenu()
        {
            Running = false;
            InMenu = true;
            if (Driving != null) { Driving.speed = 0; }
            ui.SetDriving(false);
            ui.ShowIntro(SaveData.Exists);
        }

        void BuildStage()
        {
            if (carried != null) Destroy(carried.gameObject);
            if (stage != null) Destroy(stage.gameObject);
            stage = new GameObject("Sahne").transform;
            world = new World(stage);
            chef = Person.Create(stage, "KemalUsta");
            chef.transform.position = new Vector3(0, 0, -3.4f);
            carried = Carried.Create();
            Driving = null;
            yaw = 0; pitch = 18; lookPitch = 0;
        }

        public void Continue()
        {
            if (!midDay) { StartDay(); return; }
            InMenu = false;
            Running = true;
            ui.ClosePanel();
            ui.SetDriving(Driving != null);
        }

        public void NewGame() { SaveData.Delete(); data = new SaveData(); StartDay(); }

        public void StartDay()
        {
            BuildStage();
            clock = 0; revenue = tips = expense = missed = served = 0;
            doner = 0; drinks = new int[3]; hasJar = false; cooked = 4; cutTimer = -1; near = null;
            spawnIn = 3;
            Running = true;
            InMenu = false;
            midDay = true;
            ui.ClosePanel();
        }

        public void Pause(bool paused) => Running = !paused;

        public string ClockText
        {
            get
            {
                float hours = 8 + clock / DaySeconds * 15;
                int h = Mathf.Min(23, (int)hours);
                int m = h >= 23 ? 0 : (int)((hours - h) * 60);
                return h.ToString("00") + ":" + m.ToString("00");
            }
        }

        public void Play(string sound) => audioSource.PlayOneShot(Sfx.Get(sound));
        public void Play(float freq) => Play(freq >= 980 ? "coin" : freq == 850 ? "cash" : freq == 720 || freq == 320 ? "cut" : freq == 660 ? "bell" : freq == 180 ? "angry" : "pop");

        public void Missed()
        {
            missed++;
            data.reputation = Mathf.Max(0, data.reputation - 6);
            ui.Toast("Müşteri sinirlenip gitti!");
            Play(180);
        }

        void Update()
        {
            if (!Running) return;
            float dt = Time.deltaTime;
            clock += dt;
            if (Driving == null) MovePlayer(dt); else Drive(dt);
            world.spit.Rotate(0, 40 * dt, 0);
            float fat = 0.7f + 0.3f * cooked / 6f; // pisen porsiyon azaldikca doner incelir
            world.meat.localScale = new Vector3(fat, 1, fat);

            // Ocak kendi kendine pisirir
            if (cooked < 6 && data.meat > cooked)
            {
                cookTimer += dt;
                if (cookTimer >= 6) { cooked++; cookTimer = 0; }
            }

            // Musteri gelisi: 22:00'den sonra yeni musteri yok
            spawnIn -= dt;
            if (spawnIn <= 0 && clock < DaySeconds * 14f / 15f)
            {
                var free = world.tables.FindAll(t => t.customer == null);
                if (free.Count > 0) Customer.Spawn(this, free[Random.Range(0, free.Count)], stage);
                float hour = 8 + clock / DaySeconds * 15;
                bool rush = (hour >= 12 && hour < 14) || (hour >= 18 && hour < 20);
                spawnIn = Random.Range(20f, 32f) * (rush ? 0.5f : 1f) * Mathf.Lerp(1.4f, 0.7f, data.reputation / 100f);
            }

            near = Driving == null ? Nearest() : null;
            if (cutTimer >= 0)
            {
                if (near == null || near.kind != Kind.Grill) cutTimer = -1;
                else
                {
                    cutTimer += dt;
                    if (cutTimer >= 2.5f) FinishCut();
                }
            }

            ui.SetAction(ActionText());
            ui.RefreshHud();
            if (clock >= DaySeconds) EndDay();
        }

        void LateUpdate()
        {
            if (view == null || chef == null) return;
            bool driving = Driving != null && Running;
            motor.volume = driving ? 0.45f : 0f;
            if (driving) motor.pitch = 0.8f + Mathf.Abs(Driving.speed) / 9f;
            UpdateCamera();
            bool first = Settings.Camera == CamMode.First && !InMenu;
            chef.Visible(!first);
            carried.Show(doner, drinks, hasJar, cutTimer >= 0, first && Driving == null, chef.transform, view);
        }

        void MovePlayer(float dt)
        {
            var j = ui.stick.Value;
            var move = Quaternion.Euler(0, Settings.Camera == CamMode.Top ? 0 : yaw, 0) * new Vector3(j.x, 0, j.y) * 4.2f * dt;
            var t = chef.transform;
            bool holding = doner > 0 || hasJar || drinks[0] + drinks[1] + drinks[2] > 0;
            bool moving = move.sqrMagnitude > 0.000001f;
            chef.pose = holding ? (moving ? Person.Pose.CarryWalk : Person.Pose.Carry) : (moving ? Person.Pose.Walk : Person.Pose.Idle);
            if (Settings.Camera == CamMode.First) t.rotation = Quaternion.Euler(0, yaw, 0);
            if (!moving) return;
            var p = t.position;
            var px = p + new Vector3(move.x, 0, 0);
            if (!world.Blocked(px, 0.28f)) p = px;
            var pz = p + new Vector3(0, 0, move.z);
            if (!world.Blocked(pz, 0.28f)) p = pz;
            t.position = p;
            if (Settings.Camera != CamMode.First) t.rotation = Quaternion.Slerp(t.rotation, Quaternion.LookRotation(move), 14 * dt);
        }

        // ---- arac ----
        Vehicle NearVehicle()
        {
            Vehicle best = null;
            float bestD = 99;
            foreach (var v in world.vehicles)
            {
                if (!v.Covers(chef.transform.position, 1.1f)) continue;
                float d = (v.t.position - chef.transform.position).sqrMagnitude;
                if (d < bestD) { bestD = d; best = v; }
            }
            return best;
        }

        void Enter(Vehicle v)
        {
            Driving = v;
            chef.transform.SetParent(v.t, false);
            chef.transform.localRotation = Quaternion.identity;
            chef.transform.localPosition = v.bike ? new Vector3(0, 0.3f, -0.15f) : new Vector3(0, -0.02f, -0.2f);
            chef.pose = Person.Pose.Sit;
            chef.gameObject.SetActive(v.bike);
            yaw = v.heading; pitch = 16;
            ui.SetDriving(true);
            Horn();
        }

        public void ExitVehicle()
        {
            if (Driving == null) return;
            var v = Driving;
            if (Mathf.Abs(v.speed) > 1.5f) { ui.Toast("Önce dur"); return; }
            v.speed = 0;
            var rot = Quaternion.Euler(0, v.heading, 0);
            Vector3[] spots = { new Vector3(1.6f, 0, 0), new Vector3(-1.6f, 0, 0), new Vector3(0, 0, -3f), new Vector3(0, 0, 3f) };
            foreach (var o in spots)
            {
                var p = v.t.position + rot * o;
                p.y = 0;
                if (world.Blocked(p, 0.3f)) continue;
                chef.transform.SetParent(stage, false);
                chef.transform.position = p;
                chef.transform.rotation = Quaternion.Euler(0, v.heading, 0);
                chef.gameObject.SetActive(true);
                Driving = null;
                ui.SetDriving(false);
                return;
            }
            ui.Toast("Burada inemezsin");
        }

        void Drive(float dt)
        {
            float gas, steer;
            if (Settings.DriveButtons) { gas = ui.Gas; steer = ui.Steer; }
            else { gas = ui.stick.Value.y; steer = ui.stick.Value.x; }
            Driving.Drive(world, gas, steer, dt);
        }

        public void Horn()
        {
            Play("horn");
            if (Settings.DoubleHorn) Invoke(nameof(SecondHorn), 0.2f);
        }
        void SecondHorn() => Play("horn");

        // ---- kamera ----
        public void Look(Vector2 delta)
        {
            float k = 0.04f + 0.035f * Settings.CamSpeed;
            float scale = 1080f / Mathf.Max(1, Screen.height);
            yaw += delta.x * scale * k;
            pitch = Mathf.Clamp(pitch - delta.y * scale * k * 0.6f, 4, 55);
            lookPitch = Mathf.Clamp(lookPitch - delta.y * scale * k * 0.6f, -35, 55);
            lookIdle = 0;
        }

        public void NextCamera()
        {
            Settings.Camera = (CamMode)(((int)Settings.Camera + 1) % 3);
            if (Driving == null) yaw = chef.transform.eulerAngles.y;
            ui.Toast(CamName);
        }

        public static string CamName => Settings.Camera == CamMode.Third ? "3. ŞAHIS" : Settings.Camera == CamMode.First ? "1. ŞAHIS" : "TEPEDEN";

        void UpdateCamera()
        {
            var cam = view.GetComponent<Camera>();
            if (InMenu)
            {
                menuTime += Time.unscaledDeltaTime;
                cam.fieldOfView = 50;
                var from = new Vector3(Mathf.Sin(menuTime * 0.12f) * 3f - 1.5f, 2.6f, -10.5f);
                view.position = from;
                view.rotation = Quaternion.LookRotation(new Vector3(-1.2f, 1.5f, 0) - from);
                return;
            }
            lookIdle += Time.deltaTime;
            var mode = Settings.Camera;
            cam.fieldOfView = mode == CamMode.First ? 70 : mode == CamMode.Third ? 60 : 45;
            Transform body = Driving != null ? Driving.t : chef.transform;
            if (mode == CamMode.Top)
            {
                view.position = Vector3.Lerp(view.position, body.position + new Vector3(0, 10.5f, -8.5f) * (Driving != null ? 1.3f : 1), 8 * Time.deltaTime);
                view.rotation = Quaternion.Euler(50, 0, 0);
                return;
            }
            if (Driving != null && lookIdle > 1.2f) yaw = Mathf.LerpAngle(yaw, Driving.heading, 3 * Time.deltaTime);
            if (mode == CamMode.First)
            {
                if (Driving != null)
                {
                    view.position = Driving.t.TransformPoint(Driving.bike ? new Vector3(0, 1.55f, 0.1f) : new Vector3(0, 1.72f, 0.55f));
                    view.rotation = Quaternion.Euler(lookPitch * 0.5f + 6, yaw, 0);
                }
                else
                {
                    view.position = chef.transform.position + new Vector3(0, chef.Height - 0.14f, 0);
                    view.rotation = Quaternion.Euler(lookPitch, yaw, 0);
                }
                return;
            }
            float dist = Driving != null ? (Driving.bike ? 4.5f : 7f) : 3.9f;
            var target = body.position + new Vector3(0, Driving != null ? 1.5f : 1.45f, 0);
            var back = Quaternion.Euler(pitch, yaw, 0) * Vector3.back;
            var pos = target;
            // duvarlarin icine girmesin: adim adim uzaklas
            for (float d = 0.4f; d <= dist; d += 0.2f)
            {
                var p = target + back * d;
                bool outside = Mathf.Abs(p.x) > 7.3f && p.z > -1.3f && p.y < 12;
                bool behind = Mathf.Abs(p.x) < 7.3f && p.z > 5f && p.y < 4;
                if (outside || behind || p.z < -17.6f) break;
                pos = p;
            }
            view.position = pos;
            view.rotation = Quaternion.LookRotation(target + new Vector3(0, 0.1f, 0) - pos);
        }

        Station Nearest()
        {
            Station best = null;
            float bestD = 2f;
            foreach (var s in world.stations)
            {
                var d = s.pos - chef.transform.position;
                d.y = 0;
                if (d.magnitude < bestD) { bestD = d.magnitude; best = s; }
            }
            return best;
        }

        string ActionText()
        {
            if (Driving != null) return null;
            if (near == null) { var v = NearVehicle(); return v != null ? v.title : null; }
            switch (near.kind)
            {
                case Kind.Grill: return cutTimer >= 0 ? "Kesiliyor %" + (int)(cutTimer / 2.5f * 100) : "Döner Kes\n(" + cooked + " hazır)";
                case Kind.Fridge: return "Dolap Aç";
                case Kind.PickleBarrel: return hasJar ? null : "Turşu Al";
                case Kind.Trash: return doner > 0 || hasJar || drinks[0] + drinks[1] + drinks[2] > 0 ? "Tepsiyi Boşalt" : null;
                default:
                    var t = near.table;
                    if (t.customer != null && t.customer.state == Customer.State.Paying) return "Ödeme Al";
                    if (hasJar && t.pickle < 5) return "Turşu Yenile";
                    if (t.customer != null && t.customer.state == Customer.State.Waiting) return "Masaya Ver";
                    return null;
            }
        }

        public void DoAction()
        {
            if (!Running || Driving != null) return;
            if (near == null) { var v = NearVehicle(); if (v != null) Enter(v); return; }
            switch (near.kind)
            {
                case Kind.Grill:
                    if (cutTimer >= 0) return;
                    if (doner >= MaxDoner) ui.Toast("Tepsi dolu");
                    else if (data.meat <= 0 || data.bread <= 0) ui.Toast("Et veya lavaş bitti! Telefondan sipariş ver.");
                    else if (cooked <= 0) ui.Toast("Döner henüz pişmedi");
                    else { cutTimer = 0; Play(320); }
                    break;
                case Kind.Fridge: ui.ShowFridge(); break;
                case Kind.PickleBarrel:
                    if (hasJar) return;
                    if (data.pickle < 5) ui.Toast("Turşu stoğu bitti!");
                    else { data.pickle -= 5; hasJar = true; Play(500); }
                    break;
                case Kind.Trash: doner = 0; drinks = new int[3]; hasJar = false; Play(200); break;
                case Kind.Table: TableAction(near.table); break;
            }
        }

        void TableAction(Table t)
        {
            var c = t.customer;
            if (c != null && c.state == Customer.State.Paying)
            {
                revenue += c.Price; tips += c.Tip; data.cash += c.Price + c.Tip; served++;
                data.reputation = Mathf.Min(100, data.reputation + (c.Happy ? 3 : 1));
                ui.Toast("+" + c.Price + " ₺" + (c.Tip > 0 ? "  (bahşiş " + c.Tip + " ₺)" : ""));
                Play(990);
                c.Leave();
            }
            else if (hasJar && t.pickle < 5) { t.pickle = 5; t.Refresh(); hasJar = false; Play(520); }
            else if (c != null && c.state == Customer.State.Waiting)
            {
                if (c.Serve(ref doner, drinks)) Play(780);
                else ui.Toast("Tepside istediği yok");
            }
        }

        void FinishCut()
        {
            cutTimer = -1;
            cooked--; data.meat--; data.bread--; doner++;
            Play(720);
        }

        public void TakeDrink(int i)
        {
            if (drinks[0] + drinks[1] + drinks[2] >= MaxDrink) { ui.Toast("Tepside içecek yeri yok"); return; }
            if (i == 0 && data.ayran > 0) data.ayran--;
            else if (i == 1 && data.salgam > 0) data.salgam--;
            else if (i == 2 && data.kola > 0) data.kola--;
            else { ui.Toast("Dolapta kalmadı!"); return; }
            drinks[i]++;
            Play(600);
        }

        public void Buy(int item)
        {
            int[] cost = { 700, 100, 120, 160, 220, 150 };
            if (data.cash < cost[item]) { ui.Toast("Para yetmiyor"); return; }
            data.cash -= cost[item]; expense += cost[item];
            if (item == 0) data.meat += 20;
            else if (item == 1) data.bread += 20;
            else if (item == 2) data.ayran += 12;
            else if (item == 3) data.salgam += 12;
            else if (item == 4) data.kola += 12;
            else data.pickle += 50;
            Play(850);
        }

        public void PayDebt()
        {
            int paid = data.Pay(data.NextRemaining);
            ui.Toast(paid > 0 ? "Bankaya " + paid + " ₺ ödendi" : "Ödenecek para yok");
        }

        void EndDay()
        {
            Running = false;
            midDay = false;
            ui.SetDriving(false);
            string note = "";
            bool over = false;
            if (!data.DebtDone && data.day >= SaveData.DueDay[data.paidInstallments])
            {
                int need = data.NextRemaining;
                if (data.cash >= need) { data.Pay(need); note = "Taksit ödendi: " + need + " ₺"; }
                else if (data.lateDays == 0) { data.lateDays = 1; note = "UYARI: Taksit ödenemedi! Yarın son gün."; }
                else { over = true; note = "Banka dükkâna haciz koydu."; }
            }
            string report = "Ciro: " + revenue + " ₺    Bahşiş: " + tips + " ₺\nMalzeme gideri: " + expense + " ₺\n" +
                "Servis edilen: " + served + "    Kaçan: " + missed + "\nKasa: " + data.cash + " ₺    Kalan borç: " + data.debt + " ₺\n" + note;
            if (over) SaveData.Delete();
            else { data.day++; data.Save(); }
            ui.ShowReport(report, over);
        }

        // Gun yarida kapanirsa o gunun basina donulur; kayit gun sonunda alinir.
    }
}
