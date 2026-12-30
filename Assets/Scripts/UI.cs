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

    public class UI : MonoBehaviour
    {
        public Joystick stick;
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
            var scaler = go.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 1;
            canvas = go.transform;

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

            MakeButton(canvas, Vector2.one, new Vector2(-120, -52), new Vector2(200, 80), "TELEFON", "#1F6B45", ShowPhone, true);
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
        void Update() { if (toast != null && Time.unscaledTime > toastUntil) toast.text = ""; }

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
            stick.gameObject.SetActive(false);
            Label(panel, new Vector2(0, 390), new Vector2(1200, 100), title, 60);
            return panel;
        }

        public void ClosePanel()
        {
            if (panel != null) Destroy(panel.gameObject);
            panel = null;
            stick.gameObject.SetActive(true);
        }

        Button Row(Transform p, float x, float y, float w, string text, UnityEngine.Events.UnityAction onClick) =>
            MakeButton(p, new Vector2(0.5f, 0.5f), new Vector2(x, y), new Vector2(w, 120), text, "#B85C1E", onClick);

        public void ShowIntro(bool hasSave)
        {
            var p = OpenPanel("");
            var logo = new GameObject("Logo", typeof(RectTransform), typeof(RawImage));
            logo.transform.SetParent(p, false);
            var r = (RectTransform)logo.transform;
            Place(r, new Vector2(0.5f, 0.5f), new Vector2(-370, 0)); r.sizeDelta = new Vector2(500, 500);
            logo.GetComponent<RawImage>().texture = Resources.Load<Texture2D>("Tex/logo");
            Label(p, new Vector2(260, 190), new Vector2(680, 420),
                "Yıllarca amcanın büfesinde çalıştın, dönerin sırrını çözdün. Bankadan faizsiz 50.000 ₺ çektin.\n\n" +
                "Döner kes, içeceği al, masaya götür, parayı al. Turşuyu boş bırakma, taksitleri zamanında öde!", 36);
            if (hasSave) Row(p, 260, -140, 600, "Devam Et (" + game.data.day + ". Gün)", game.StartDay);
            Row(p, 260, -290, 600, "Yeni Oyun", game.NewGame);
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
