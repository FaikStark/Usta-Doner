using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace UstaDoner
{
    public class Joystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public RectTransform knob;
        public Vector2 Value { get; private set; }

        public void OnPointerDown(PointerEventData e) => OnDrag(e);
        public void OnDrag(PointerEventData e)
        {
            var rt = (RectTransform)transform;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(rt, e.position, null, out var local);
            float radius = rt.rect.width / 2;
            var v = Vector2.ClampMagnitude((local - rt.rect.center) / radius, 1);
            Value = v;
            knob.anchoredPosition = v * radius * 0.7f;
        }
        public void OnPointerUp(PointerEventData e) { Value = Vector2.zero; knob.anchoredPosition = Vector2.zero; }
        void OnDisable() { Value = Vector2.zero; if (knob != null) knob.anchoredPosition = Vector2.zero; }
    }

    // Ekranda surukleyerek etrafa bakma
    public class LookPad : MonoBehaviour, IDragHandler
    {
        public Game game;
        public void OnDrag(PointerEventData e) { if (game.Running) game.Look(e.delta); }
    }

    // Basili tutulan surus dugmesi
    public class Hold : MonoBehaviour, IPointerDownHandler, IPointerUpHandler
    {
        public bool down;
        public void OnPointerDown(PointerEventData e) => down = true;
        public void OnPointerUp(PointerEventData e) => down = false;
        void OnDisable() => down = false;
    }

    public class UI : MonoBehaviour
    {
        public Joystick stick;
        Hold left, right, gas, brake;
        GameObject driveButtons, exitButton, hornButton;
        CanvasScaler scaler;
        Text fpsText;
        float fpsSmooth = 60;
        bool driving;
        int tab;
        public float Gas => (gas.down ? 1 : 0) - (brake.down ? 1 : 0);
        public float Steer => (right.down ? 1 : 0) - (left.down ? 1 : 0);
        Game game;
        Transform canvas, panel;
        Text tray, toast, actionText;
        GameObject action;
        float toastUntil;
        Sprite circle, rounded;
        Text cashText, debtText, timeText, repText;

        public void Build(Game g)
        {
            game = g;
            circle = Art.Circle();
            rounded = Art.Rounded();
            new GameObject("EventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
            var go = new GameObject("Canvas", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            go.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay;
            scaler = go.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 1;
            canvas = go.transform;

            var look = new GameObject("Bakis", typeof(RectTransform), typeof(Image), typeof(LookPad));
            look.transform.SetParent(canvas, false);
            var lr = (RectTransform)look.transform;
            lr.anchorMin = Vector2.zero; lr.anchorMax = Vector2.one; lr.offsetMin = lr.offsetMax = Vector2.zero;
            look.GetComponent<Image>().color = Color.clear;
            look.GetComponent<LookPad>().game = g;

            cashText = Chip(-650, 300, "#1F6B45F2");
            debtText = Chip(-170, 620, "#8E1F17F2");
            timeText = Chip(330, 340, "#3A130CF2");
            repText = Chip(630, 220, "#B85C1EF2");
            var trayBox = Box(canvas, new Vector2(0.5f, 0), new Vector2(0, 55), new Vector2(900, 74), "#3A130CDD");
            tray = Label(trayBox, Vector2.zero, new Vector2(880, 70), "", 32);
            toast = Label(canvas, new Vector2(0, 300), new Vector2(1400, 80), "", 44);

            var joy = Box(canvas, Vector2.zero, new Vector2(250, 230), new Vector2(330, 330), "#3A130C66");
            Circle(joy);
            var knob = Box(joy, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(140, 140), "#FFC83DEE");
            Circle(knob);
            knob.GetComponent<Image>().raycastTarget = false;
            stick = joy.gameObject.AddComponent<Joystick>();
            stick.knob = (RectTransform)knob;

            action = MakeButton(canvas, new Vector2(1, 0), new Vector2(-230, 230), new Vector2(300, 300), "", "#E8702A", () => game.DoAction()).gameObject;
            Circle(action.transform);
            actionText = action.GetComponentInChildren<Text>();
            action.SetActive(false);

            MakeButton(canvas, Vector2.one, new Vector2(-130, -55), new Vector2(220, 88), "TELEFON", "#1F6B45", ShowPhone, true);
            MakeButton(canvas, Vector2.one, new Vector2(-130, -160), new Vector2(220, 88), "KAMERA", "#2A2725", () => { if (game.Running) game.NextCamera(); });
            MakeButton(canvas, new Vector2(0, 1), new Vector2(130, -55), new Vector2(220, 88), "MENÜ", "#2A2725", () => { if (panel == null && game.Running) ShowSettings(); });

            driveButtons = new GameObject("Surus", typeof(RectTransform));
            driveButtons.transform.SetParent(canvas, false);
            var dr = (RectTransform)driveButtons.transform;
            dr.anchorMin = Vector2.zero; dr.anchorMax = Vector2.one; dr.offsetMin = dr.offsetMax = Vector2.zero;
            left = HoldButton(Vector2.zero, new Vector2(170, 210), "◄", "#2A2725DD");
            right = HoldButton(Vector2.zero, new Vector2(430, 210), "►", "#2A2725DD");
            gas = HoldButton(new Vector2(1, 0), new Vector2(-190, 260), "GAZ", "#1F6B45EE");
            brake = HoldButton(new Vector2(1, 0), new Vector2(-450, 180), "FREN\nGERİ", "#8E1F17EE");
            driveButtons.SetActive(false);
            exitButton = MakeButton(canvas, new Vector2(1, 0.5f), new Vector2(-140, 40), new Vector2(230, 110), "İN", "#FFB800", () => game.ExitVehicle()).gameObject;
            hornButton = MakeButton(canvas, new Vector2(1, 0.5f), new Vector2(-390, 40), new Vector2(230, 110), "KORNA", "#B85C1E", () => game.Horn()).gameObject;
            exitButton.SetActive(false); hornButton.SetActive(false);
            fpsText = Label(canvas, Vector2.zero, new Vector2(260, 50), "", 28);
            Place(fpsText.rectTransform, new Vector2(0, 1), new Vector2(140, -135));
            ApplySize();
        }

        Hold HoldButton(Vector2 anchor, Vector2 pos, string text, string color)
        {
            var box = Box(driveButtons.transform, anchor, pos, new Vector2(230, 230), color);
            Circle(box);
            Label(box, Vector2.zero, new Vector2(230, 230), text, 46);
            return box.gameObject.AddComponent<Hold>();
        }

        void ApplySize()
        {
            float k = Settings.UiSize == 0 ? 1.15f : Settings.UiSize == 1 ? 1f : 0.93f;
            scaler.referenceResolution = new Vector2(1920, 1080) * k;
        }

        public void SetDriving(bool on)
        {
            driving = on;
            Controls();
        }

        // Panel acikken oyun dugmeleri gizlenir
        void Controls()
        {
            bool free = panel == null;
            bool buttons = driving && Settings.DriveButtons;
            stick.gameObject.SetActive(free && !buttons);
            driveButtons.SetActive(free && buttons);
            exitButton.SetActive(free && driving);
            hornButton.SetActive(free && driving);
        }

        void Circle(Transform t)
        {
            var i = t.GetComponent<Image>();
            i.sprite = circle; i.type = Image.Type.Simple;
        }

        Text Chip(float x, float width, string color)
        {
            var box = Box(canvas, new Vector2(0.5f, 1), new Vector2(x, -52), new Vector2(width, 80), color);
            return Label(box, Vector2.zero, new Vector2(width - 16, 76), "", 32);
        }

        static void Place(RectTransform r, Vector2 anchor, Vector2 pos) { r.anchorMin = r.anchorMax = anchor; r.anchoredPosition = pos; }

        Transform Box(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string color)
        {
            var g = new GameObject("Kutu", typeof(RectTransform), typeof(Image));
            g.transform.SetParent(parent, false);
            var r = (RectTransform)g.transform;
            Place(r, anchor, pos); r.sizeDelta = size;
            var image = g.GetComponent<Image>();
            image.color = Art.Hex(color);
            image.sprite = rounded;
            image.type = Image.Type.Sliced;
            var shadow = g.AddComponent<Shadow>();
            shadow.effectColor = new Color(0, 0, 0, 0.35f);
            shadow.effectDistance = new Vector2(0, -7);
            return g.transform;
        }

        Text Label(Transform parent, Vector2 pos, Vector2 size, string text, int fontSize)
        {
            var g = new GameObject("Metin", typeof(RectTransform), typeof(Text), typeof(Outline));
            g.transform.SetParent(parent, false);
            var r = (RectTransform)g.transform;
            Place(r, new Vector2(0.5f, 0.5f), pos); r.sizeDelta = size;
            var t = g.GetComponent<Text>();
            t.font = Art.Font; t.fontSize = fontSize; t.fontStyle = FontStyle.Bold;
            t.alignment = TextAnchor.MiddleCenter; t.color = Art.Hex("#FFF3D6");
            t.text = text; t.raycastTarget = false;
            g.GetComponent<Outline>().effectColor = new Color(0.1f, 0.03f, 0.02f);
            return t;
        }

        Button MakeButton(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string text, string color, UnityEngine.Events.UnityAction onClick, bool keep = false)
        {
            var box = Box(parent, anchor, pos, size, color);
            var b = box.gameObject.AddComponent<Button>();
            b.onClick.AddListener(onClick);
            Label(box, Vector2.zero, size, text, 36);
            return b;
        }

        public void SetAction(string text)
        {
            action.SetActive(text != null);
            if (text != null) actionText.text = text;
        }

        public void Toast(string text) { toast.text = text; toastUntil = Time.unscaledTime + 2.5f; }
        void Update()
        {
            if (toast != null && Time.unscaledTime > toastUntil) toast.text = "";
            if (fpsText == null) return;
            fpsSmooth = Mathf.Lerp(fpsSmooth, 1f / Mathf.Max(0.001f, Time.unscaledDeltaTime), 0.05f);
            fpsText.text = Settings.ShowFps ? Mathf.RoundToInt(fpsSmooth) + " FPS" : "";
        }

        public void RefreshHud()
        {
            var d = game.data;
            cashText.text = "KASA  " + d.cash + " ₺";
            debtText.text = d.DebtDone ? "BORÇ BİTTİ!" : "BORÇ " + d.debt + " ₺  •  " + SaveData.DueDay[d.paidInstallments] + ". gün " + d.NextRemaining + " ₺";
            timeText.text = d.day + ". GÜN  " + game.ClockText;
            repText.text = "★ " + d.reputation;
            tray.text = "Tepsi: Döner " + game.doner + "  Ayran " + game.drinks[0] + "  Şalgam " + game.drinks[1] + "  Kola " + game.drinks[2] + (game.hasJar ? "  + Turşu kabı" : "");
        }

        Transform OpenPanel(string title)
        {
            ClosePanel();
            panel = Box(canvas, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1300, 920), "#5A1A12FA");
            action.SetActive(false);
            Controls();
            Label(panel, new Vector2(0, 390), new Vector2(1200, 100), title, 60);
            return panel;
        }

        public void ClosePanel()
        {
            if (panel != null) Destroy(panel.gameObject);
            panel = null;
            Controls();
        }

        Button Row(Transform p, float x, float y, float w, string text, UnityEngine.Events.UnityAction onClick) =>
            MakeButton(p, new Vector2(0.5f, 0.5f), new Vector2(x, y), new Vector2(w, 120), text, "#B85C1E", onClick);

        Button Styled(Transform p, Vector2 pos, Vector2 size, string text, int style, UnityEngine.Events.UnityAction onClick)
        {
            // 0 koyu, 1 sari, 2 krem, 3 kirmizi
            string[] bg = { "#2A2725", "#FFB800", "#F7E3C1", "#C62D22" };
            var b = MakeButton(p, new Vector2(0.5f, 0.5f), pos, size, text, bg[style], onClick);
            var label = b.GetComponentInChildren<Text>();
            bool dark = style == 1 || style == 2;
            label.color = Art.Hex(dark ? "#1B1712" : "#FFF3D6");
            label.GetComponent<Outline>().enabled = !dark;
            label.fontSize = 40;
            return b;
        }

        public void ShowIntro(bool hasSave)
        {
            var p = OpenPanel("");
            p.GetComponent<Image>().color = Color.clear;
            p.GetComponent<Shadow>().enabled = false;
            var r = (RectTransform)p;
            r.anchorMin = r.anchorMax = new Vector2(0, 0.5f);
            r.sizeDelta = new Vector2(760, 1000);
            r.anchoredPosition = new Vector2(470, 0);
            // zincirle asili ahsap tabela
            Box(p, new Vector2(0.5f, 0.5f), new Vector2(-220, 470), new Vector2(14, 130), "#4A3A28");
            Box(p, new Vector2(0.5f, 0.5f), new Vector2(220, 470), new Vector2(14, 130), "#4A3A28");
            var sign = Box(p, new Vector2(0.5f, 0.5f), new Vector2(0, 310), new Vector2(660, 260), "#6B3E1F");
            var inner = Box(sign, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(620, 224), "#8A5530");
            var title = Label(inner, new Vector2(0, 32), new Vector2(600, 130), "USTA DÖNER", 86);
            title.color = Art.Hex("#FFC83D");
            Label(inner, new Vector2(0, -62), new Vector2(600, 60), "Mahalle Efsanesi", 38);

            float y = 90;
            if (hasSave) { Styled(p, new Vector2(0, y), new Vector2(600, 130), "DEVAM ET  •  " + game.data.day + ". GÜN", 1, game.Continue); y -= 150; }
            Styled(p, new Vector2(0, y), new Vector2(600, 110), "YENİ OYUN", hasSave ? 0 : 1, game.NewGame); y -= 128;
            Styled(p, new Vector2(0, y), new Vector2(600, 110), "AYARLAR", 0, () => ShowSettings()); y -= 128;
            Styled(p, new Vector2(0, y), new Vector2(600, 110), "REHBER", 0, ShowGuide);
            if (hasSave)
                Label(p, new Vector2(0, -470), new Vector2(720, 60), "Kasa " + game.data.cash + " ₺    Borç " + game.data.debt + " ₺", 34);
        }

        void ShowGuide()
        {
            var p = OpenPanel("REHBER");
            Label(p, new Vector2(0, 30), new Vector2(1180, 560),
                "Ocağa git, döneri kes. Dolaptan içeceği al, müşterinin masasına götür. Yemek bitince ödemeyi al.\n\n" +
                "Boşalan turşu kabını yenile. Stok azalınca TELEFON'dan sipariş ver.\n\n" +
                "Borç taksitleri: 3, 6, 10, 14 ve 18. gün. Bir gün gecikme hakkın var.\n\n" +
                "Arabaların veya motorun yanına gidip BİN'e bas. Etrafa bakmak için ekranı sürükle.", 34);
            Styled(p, new Vector2(0, -360), new Vector2(420, 110), "TAMAM", 1, CloseMenu);
        }

        void CloseMenu()
        {
            ClosePanel();
            if (game.InMenu) ShowIntro(SaveData.Exists);
            else game.Pause(false);
        }

        public void ShowSettings()
        {
            game.Pause(true);
            DrawSettings();
        }

        void Setting(Transform p, float y, string name, string value, UnityEngine.Events.UnityAction minus, UnityEngine.Events.UnityAction plus)
        {
            var l = Label(p, new Vector2(-260, y), new Vector2(520, 90), name, 44);
            l.alignment = TextAnchor.MiddleLeft;
            Styled(p, new Vector2(210, y), new Vector2(110, 92), "-", 2, () => { minus(); DrawSettings(); });
            var v = Label(p, new Vector2(375, y), new Vector2(210, 90), value, 42);
            v.color = Art.Hex("#FFB800");
            Styled(p, new Vector2(540, y), new Vector2(110, 92), "+", 2, () => { plus(); DrawSettings(); });
        }

        void Toggle(Transform p, float y, string name, string value, UnityEngine.Events.UnityAction next)
        {
            var l = Label(p, new Vector2(-260, y), new Vector2(520, 90), name, 44);
            l.alignment = TextAnchor.MiddleLeft;
            Styled(p, new Vector2(375, y), new Vector2(440, 92), value, 2, () => { next(); DrawSettings(); });
        }

        void DrawSettings()
        {
            var p = OpenPanel("");
            p.GetComponent<Image>().color = Art.Hex("#0B121AF7");
            ((RectTransform)p).sizeDelta = new Vector2(1420, 940);
            string[] tabs = { "OYUN", "GÖRÜNTÜ", "DİĞER" };
            for (int i = 0; i < tabs.Length; i++)
            {
                int n = i;
                Styled(p, new Vector2(-420 + i * 420, 380), new Vector2(390, 110), tabs[i], tab == i ? 1 : 0, () => { tab = n; DrawSettings(); });
            }
            if (tab == 0)
            {
                Setting(p, 240, "Ses", Settings.Volume.ToString(), () => Settings.Volume--, () => Settings.Volume++);
                Toggle(p, 130, "Sürüş", Settings.DriveButtons ? "DÜĞMELER" : "JOYSTICK", () => Settings.DriveButtons = !Settings.DriveButtons);
                Toggle(p, 20, "Kamera", Game.CamName, () => Settings.Camera = (CamMode)(((int)Settings.Camera + 1) % 3));
                Setting(p, -90, "Kamera hızı", Settings.CamSpeed.ToString(), () => Settings.CamSpeed--, () => Settings.CamSpeed++);
                Toggle(p, -200, "Korna", Settings.DoubleHorn ? "ÇİFT" : "TEK", () => Settings.DoubleHorn = !Settings.DoubleHorn);
            }
            else if (tab == 1)
            {
                string[] q = { "DÜŞÜK", "ORTA", "YÜKSEK" };
                string[] sizes = { "Küçük", "Normal", "Büyük" };
                Setting(p, 240, "Grafik", q[Settings.Graphics], () => Settings.Graphics--, () => Settings.Graphics++);
                Toggle(p, 130, "FPS", Settings.Fps60 ? "60" : "30", () => Settings.Fps60 = !Settings.Fps60);
                Toggle(p, 20, "Gölge", Settings.Shadows ? "AÇIK" : "KAPALI", () => Settings.Shadows = !Settings.Shadows);
                Setting(p, -90, "Arayüz", sizes[Settings.UiSize], () => { Settings.UiSize--; ApplySize(); }, () => { Settings.UiSize++; ApplySize(); });
                Toggle(p, -200, "FPS göstergesi", Settings.ShowFps ? "AÇIK" : "KAPALI", () => Settings.ShowFps = !Settings.ShowFps);
            }
            else
            {
                var l = Label(p, new Vector2(-260, 220), new Vector2(520, 90), "Baştan başla", 44);
                l.alignment = TextAnchor.MiddleLeft;
                Styled(p, new Vector2(375, 220), new Vector2(440, 92), "YENİ OYUN", 3, ConfirmNew);
                Label(p, new Vector2(0, 50), new Vector2(1250, 100), "Kayıt telefonda tutulur ve gün sonunda alınır.", 34);
                Label(p, new Vector2(0, -110), new Vector2(1250, 160), "Lisanslar: Mobilya ve mutfak modelleri KayKit (CC0). Karakterler, sokak, binalar ve araçlar bu oyun için hazırlandı.", 30);
            }
            Styled(p, new Vector2(-260, -380), new Vector2(440, 120), "TAMAM", 1, CloseMenu);
            if (!game.InMenu) Styled(p, new Vector2(260, -380), new Vector2(440, 120), "ANA MENÜ", 2, game.ShowMenu);
        }

        void ConfirmNew()
        {
            var p = OpenPanel("EMİN MİSİN?");
            Label(p, new Vector2(0, 60), new Vector2(1100, 200), "Kayıtlı oyunun silinecek.", 42);
            Styled(p, new Vector2(-260, -250), new Vector2(440, 120), "SİL VE BAŞLA", 3, game.NewGame);
            Styled(p, new Vector2(260, -250), new Vector2(440, 120), "VAZGEÇ", 2, DrawSettings);
        }

        public void ShowFridge()
        {
            game.Pause(true);
            var p = OpenPanel("İÇECEK DOLABI");
            var d = game.data;
            Row(p, -400, 80, 360, "Ayran (" + d.ayran + ")", () => Take(0));
            Row(p, 0, 80, 360, "Şalgam (" + d.salgam + ")", () => Take(1));
            Row(p, 400, 80, 360, "Kola (" + d.kola + ")", () => Take(2));
            Row(p, 0, -320, 400, "Kapat", Resume);
        }

        void Take(int i) { game.TakeDrink(i); RefreshHud(); Resume(); }
        void Resume() { ClosePanel(); game.Pause(false); }

        public void ShowPhone()
        {
            if (panel != null || !game.Running) return;
            game.Pause(true);
            DrawPhone();
        }

        void DrawPhone()
        {
            var d = game.data;
            var p = OpenPanel("TELEFON");
            Label(p, new Vector2(0, 300), new Vector2(1200, 60), "Stok: Et " + d.meat + "  Lavaş " + d.bread + "  Ayran " + d.ayran + "  Şalgam " + d.salgam + "  Kola " + d.kola + "  Turşu " + d.pickle, 32);
            string[] items = { "Et 20 porsiyon - 700 ₺", "Lavaş 20 adet - 100 ₺", "Ayran 12'li - 120 ₺", "Şalgam 12'li - 160 ₺", "Kola 12'li - 220 ₺", "Turşu 50 porsiyon - 150 ₺" };
            for (int i = 0; i < items.Length; i++)
            {
                int n = i;
                Row(p, i % 2 == 0 ? -310 : 310, 190 - (i / 2) * 140, 580, items[i], () => { game.Buy(n); RefreshHud(); DrawPhone(); });
            }
            if (!d.DebtDone) Row(p, -310, -250, 580, "Banka: " + d.NextRemaining + " ₺ öde", () => { game.PayDebt(); RefreshHud(); DrawPhone(); });
            Row(p, 310, -250, 580, "Kapat", Resume);
        }

        public void ShowReport(string report, bool over)
        {
            action.SetActive(false);
            var p = OpenPanel(over ? "OYUN BİTTİ" : "GÜN SONU RAPORU");
            Label(p, new Vector2(0, 80), new Vector2(1200, 440), report, 42);
            if (over) Row(p, 0, -320, 600, "Baştan Başla", game.NewGame);
            else Row(p, 0, -320, 600, "Yeni Güne Başla", game.StartDay);
        }
    }
}
