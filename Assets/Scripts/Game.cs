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

        Transform player, stage;
        float spawnIn, cookTimer, cutTimer = -1;
        AudioSource audioSource;
        Station near;

        void Start()
        {
            Application.targetFrameRate = 60;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            audioSource = gameObject.AddComponent<AudioSource>();
            gameObject.AddComponent<AudioListener>();

            var cam = new GameObject("Kamera").AddComponent<Camera>();
            cam.tag = "MainCamera";
            cam.fieldOfView = 45;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Art.Hex("#A8D8F0");
            var sun = new GameObject("Gunes").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = Art.Hex("#FFF1D6");
            sun.transform.rotation = Quaternion.Euler(50, -30, 0);
            sun.intensity = 1.05f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 0.55f;
            QualitySettings.shadows = ShadowQuality.All;
            QualitySettings.shadowResolution = ShadowResolution.High;
            QualitySettings.shadowDistance = 40;
            QualitySettings.antiAliasing = 4;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.72f, 0.75f, 0.82f);
            RenderSettings.ambientEquatorColor = new Color(0.6f, 0.55f, 0.5f);
            RenderSettings.ambientGroundColor = new Color(0.35f, 0.3f, 0.26f);

            data = SaveData.Load();
            ui = gameObject.AddComponent<UI>();
            ui.Build(this);
            BuildStage();
            ui.ShowIntro(SaveData.Exists);
        }

        void BuildStage()
        {
            if (stage != null) Destroy(stage.gameObject);
            stage = new GameObject("Sahne").transform;
            world = new World(stage);
            player = Models.Person(stage, "character-male-a", true);
            player.position = new Vector3(-2, 0, 1.8f);
            FollowCamera(true);
        }

        public void NewGame() { SaveData.Delete(); data = new SaveData(); StartDay(); }

        public void StartDay()
        {
            BuildStage();
            clock = 0; revenue = tips = expense = missed = served = 0;
            doner = 0; drinks = new int[3]; hasJar = false; cooked = 4; cutTimer = -1; near = null;
            spawnIn = 3;
            Running = true;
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

        public void Play(float freq) => audioSource.PlayOneShot(Art.Tone(freq, 0.15f));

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
            MovePlayer(dt);
            FollowCamera(false);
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

            near = Nearest();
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

        void MovePlayer(float dt)
        {
            var j = ui.stick.Value;
            var move = new Vector3(j.x, 0, j.y) * 5f * dt;
            if (move.sqrMagnitude < 0.000001f) { Models.Anim(player, "idle"); return; }
            Models.Anim(player, "walk");
            var p = player.position;
            var px = p + new Vector3(move.x, 0, 0);
            if (!world.Blocked(px, 0.3f)) p = px;
            var pz = p + new Vector3(0, 0, move.z);
            if (!world.Blocked(pz, 0.3f)) p = pz;
            player.position = p;
            player.rotation = Quaternion.LookRotation(move);
        }

        void FollowCamera(bool snap)
        {
            var cam = Camera.main;
            if (cam == null) return;
            var target = player.position + new Vector3(0, 10.5f, -8.5f);
            cam.transform.position = snap ? target : Vector3.Lerp(cam.transform.position, target, 6 * Time.deltaTime);
            cam.transform.rotation = Quaternion.Euler(50, 0, 0);
        }

        Station Nearest()
        {
            Station best = null;
            float bestD = 2f;
            foreach (var s in world.stations)
            {
                var d = s.pos - player.position;
                d.y = 0;
                if (d.magnitude < bestD) { bestD = d.magnitude; best = s; }
            }
            return best;
        }

        string ActionText()
        {
            if (near == null) return null;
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
            if (!Running || near == null) return;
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
