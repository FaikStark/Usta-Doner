using UnityEngine;
using UnityEngine.UI;

namespace UstaDoner
{
    // Oyun ici akilli telefon: ana ekran ve uygulamalar.
    public partial class UI
    {
        enum App { Home, Shop, Bank, Messages, Delivery }
        App app;
        Sprite wallpaper;
        Sprite[] icons;

        public void ShowPhone()
        {
            if (panel != null || !game.Running) return;
            game.Pause(true);
            app = App.Home;
            DrawPhone();
        }

        void Open(App a) { app = a; DrawPhone(); }

        // duz (golgesiz) yuvarlak kutu
        RectTransform Card(Transform parent, float x, float y, float w, float h, string color, float round = 1)
        {
            var box = Box(parent, new Vector2(0.5f, 0.5f), new Vector2(x, y), new Vector2(w, h), color);
            box.GetComponent<Shadow>().enabled = false;
            box.GetComponent<Image>().pixelsPerUnitMultiplier = 1f / round;
            return (RectTransform)box;
        }

        Text Flat(Transform parent, float x, float y, float w, float h, string text, int size, string color = "#FFFFFF", TextAnchor align = TextAnchor.MiddleCenter)
        {
            var t = Label(parent, new Vector2(x, y), new Vector2(w, h), text, size);
            t.GetComponent<Outline>().enabled = false;
            t.color = Art.Hex(color);
            t.alignment = align;
            return t;
        }

        void Tap(RectTransform card, UnityEngine.Events.UnityAction onClick)
        {
            var b = card.gameObject.AddComponent<Button>();
            b.onClick.AddListener(() => { game.Play("pop"); onClick(); });
        }

        static Sprite Paint(int w, int h, System.Func<float, float, Color> f)
        {
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false);
            t.wrapMode = TextureWrapMode.Clamp;
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++) t.SetPixel(x, y, f((x + 0.5f) / w, (y + 0.5f) / h));
            t.Apply();
            return Sprite.Create(t, new Rect(0, 0, w, h), Vector2.one * 0.5f, 100);
        }

        static bool In(float u, float v, float x0, float y0, float x1, float y1) => u >= x0 && u <= x1 && v >= y0 && v <= y1;
        static bool Dot(float u, float v, float x, float y, float r) => (u - x) * (u - x) + (v - y) * (v - y) <= r * r;

        // beyaz simgeler: 0 torba, 1 banka, 2 mesaj, 3 motor
        static Sprite Icon(int kind) => Paint(128, 128, (u, v) =>
        {
            bool on;
            if (kind == 0) on = In(u, v, 0.24f, 0.18f, 0.76f, 0.62f) || (Dot(u, v, 0.5f, 0.62f, 0.18f) && !Dot(u, v, 0.5f, 0.62f, 0.12f) && v > 0.62f);
            else if (kind == 1) on = In(u, v, 0.18f, 0.18f, 0.82f, 0.27f) || (v > 0.66f && v < 0.86f - Mathf.Abs(u - 0.5f) * 0.6f) ||
                In(u, v, 0.25f, 0.3f, 0.34f, 0.63f) || In(u, v, 0.455f, 0.3f, 0.545f, 0.63f) || In(u, v, 0.66f, 0.3f, 0.75f, 0.63f);
            else if (kind == 2) on = (In(u, v, 0.18f, 0.34f, 0.82f, 0.78f) || (v < 0.34f && v > 0.18f && u > 0.28f && u < 0.28f + (v - 0.18f) * 1.4f)) &&
                !Dot(u, v, 0.34f, 0.56f, 0.05f) && !Dot(u, v, 0.5f, 0.56f, 0.05f) && !Dot(u, v, 0.66f, 0.56f, 0.05f);
            else on = (Dot(u, v, 0.28f, 0.3f, 0.12f) && !Dot(u, v, 0.28f, 0.3f, 0.05f)) || (Dot(u, v, 0.74f, 0.3f, 0.12f) && !Dot(u, v, 0.74f, 0.3f, 0.05f)) ||
                In(u, v, 0.3f, 0.38f, 0.66f, 0.47f) || In(u, v, 0.18f, 0.52f, 0.44f, 0.76f) || In(u, v, 0.66f, 0.38f, 0.74f, 0.72f) || In(u, v, 0.56f, 0.69f, 0.74f, 0.76f);
            return on ? Color.white : Color.clear;
        });

        void AppIcon(Transform screen, float x, float y, int icon, string name, string color, UnityEngine.Events.UnityAction open)
        {
            var c = Card(screen, x, y, 150, 150, color, 1.3f);
            var img = new GameObject("Simge", typeof(RectTransform), typeof(Image));
            img.transform.SetParent(c, false);
            ((RectTransform)img.transform).sizeDelta = new Vector2(120, 120);
            var i = img.GetComponent<Image>();
            i.sprite = icons[icon]; i.raycastTarget = false;
            Tap(c, open);
            Flat(screen, x, y - 104, 220, 44, name, 26);
        }

        void DrawPhone()
        {
            if (wallpaper == null)
            {
                wallpaper = Paint(8, 256, (u, v) => Color.Lerp(Art.Hex("#3B0F12"), Art.Hex("#D9702B"), v * v));
                icons = new[] { Icon(0), Icon(1), Icon(2), Icon(3) };
            }
            ClosePanel();
            // karartilmis arka plan; telefon ortada
            var dim = new GameObject("Karartma", typeof(RectTransform), typeof(Image));
            dim.transform.SetParent(canvas, false);
            var dr = (RectTransform)dim.transform;
            dr.anchorMin = Vector2.zero; dr.anchorMax = Vector2.one; dr.offsetMin = dr.offsetMax = Vector2.zero;
            dim.GetComponent<Image>().color = new Color(0, 0, 0, 0.55f);
            panel = dr;
            action.SetActive(false);
            Controls();

            Card(dr, 268, 190, 14, 110, "#3A3D42");                  // ses tusu
            var frame = Card(dr, 0, 0, 540, 990, "#585D66", 2.6f);   // metal cerceve
            var body = Card(frame, 0, 0, 528, 978, "#0B0B0D", 2.5f);
            var screen = Card(body, 0, 0, 500, 950, "#FFFFFF", 2.1f);
            var si = screen.GetComponent<Image>();
            if (app == App.Home) { screen.gameObject.AddComponent<Mask>(); var wp = Card(screen, 0, 0, 500, 950, "#FFFFFF").GetComponent<Image>(); wp.sprite = wallpaper; wp.type = Image.Type.Simple; wp.raycastTarget = false; }
            else si.color = Art.Hex("#F4F1EC");

            string ink = app == App.Home ? "#FFFFFF" : "#1B1712";
            Flat(screen, -170, 438, 120, 40, game.ClockText, 28, ink);
            Card(screen, 0, 440, 130, 36, "#0B0B0D", 0.6f);             // kamera adasi
            Card(screen, 183, 438, 54, 26, app == App.Home ? "#FFFFFF66" : "#1B171244", 0.3f);
            Card(screen, 177, 438, 36, 18, ink, 0.2f);
            Flat(screen, 115, 438, 80, 40, "5G", 24, ink);

            var d = game.data;
            if (app == App.Home)
            {
                Flat(screen, 0, 320, 480, 130, game.ClockText, 110);
                Flat(screen, 0, 235, 480, 40, d.day + ". gün  •  ★ " + d.reputation, 28, "#FFE7C2");
                AppIcon(screen, -110, 70, 0, "Toptancı", "#1F8A55", () => Open(App.Shop));
                AppIcon(screen, 110, 70, 1, "Banka", "#1E5AA8", () => Open(App.Bank));
                AppIcon(screen, -110, -180, 2, "Mesajlar", "#2FAE4E", () => Open(App.Messages));
                AppIcon(screen, 110, -180, 3, "MahalleSepet", "#D7263D", () => Open(App.Delivery));
            }
            else
            {
                string[] titles = { "", "Toptancı", "Mahalle Bank", "Mesajlar", "MahalleSepet" };
                Flat(screen, 0, 370, 460, 60, titles[(int)app], 40, ink);
                var back = Card(screen, -200, 370, 70, 70, "#E4DED4", 1.2f);
                Flat(back, 0, 4, 70, 70, "‹", 54, ink);
                Tap(back, () => Open(App.Home));
                if (app == App.Shop) ShopApp(screen);
                else if (app == App.Bank) BankApp(screen);
                else if (app == App.Messages) MessageApp(screen);
                else
                {
                    Flat(screen, 0, 60, 420, 80, "Yakında", 52, "#D7263D");
                    Flat(screen, 0, -60, 400, 160, "Paket siparişleri ve kuryeler sonraki sürümde açılacak.", 30, "#6B645A");
                }
            }
            var bar = Card(screen, 0, -440, 200, 14, ink, 0.25f);      // ana ekran cubugu
            bar.GetComponent<Image>().raycastTarget = false;
            var home = Card(screen, 0, -440, 260, 60, "#00000000");
            Tap(home, () => { if (app == App.Home) Resume(); else Open(App.Home); });

            var close = Card(dr, 420, 420, 110, 110, "#2A2725", 1.8f);
            Flat(close, 0, 0, 110, 110, "✕", 56);
            Tap(close, Resume);
            if (toast != null) toast.transform.SetAsLastSibling();
        }

        void ShopApp(Transform s)
        {
            var d = game.data;
            Flat(s, 0, 305, 460, 40, "Kasa: " + d.cash + " ₺", 30, "#1F6B45");
            string[] names = { "Et (20 porsiyon)", "Lavaş (20 adet)", "Ayran (12'li)", "Şalgam (12'li)", "Kola (12'li)", "Turşu (50 porsiyon)" };
            int[] stock = { d.meat, d.bread, d.ayran, d.salgam, d.kola, d.pickle };
            int[] cost = { 700, 100, 120, 160, 220, 150 };
            string[] tint = { "#8A3D14", "#E0B566", "#8FB7D9", "#7B1E3A", "#3B1F18", "#6FAE3C" };
            for (int i = 0; i < names.Length; i++)
            {
                int n = i;
                var c = Card(s, 0, 215 - i * 112, 464, 100, "#FFFFFF", 0.9f);
                Card(c, -186, 0, 68, 68, tint[i], 1.2f);
                Flat(c, 0, 18, 270, 40, names[i], 27, "#1B1712", TextAnchor.MiddleLeft);
                Flat(c, 0, -22, 270, 36, "Stok: " + stock[i], 24, stock[i] < 8 ? "#C62D22" : "#6B645A", TextAnchor.MiddleLeft);
                var buy = Card(c, 164, 0, 118, 66, d.cash >= cost[i] ? "#1F8A55" : "#A9A298", 0.9f);
                Flat(buy, 0, 0, 118, 66, cost[i] + " ₺", 27);
                Tap(buy, () => { game.Buy(n); RefreshHud(); DrawPhone(); });
            }
        }

        void BankApp(Transform s)
        {
            var d = game.data;
            var card = Card(s, 0, 240, 464, 170, "#1E5AA8", 1.3f);
            Flat(card, 0, 46, 420, 40, "Esnaf Başlangıç Kredisi", 26, "#CFE0F5");
            Flat(card, 0, -4, 420, 60, "Kalan " + d.debt + " ₺", 46);
            Card(card, 0, -55, 400, 16, "#FFFFFF44", 0.25f);
            float done = Mathf.Clamp01(1 - d.debt / 50000f);
            if (done > 0) Card(card, -200 + 200 * done, -55, 400 * done, 16, "#FFC83D", 0.25f);
            for (int i = 0; i < SaveData.Amount.Length; i++)
            {
                bool paid = i < d.paidInstallments, next = i == d.paidInstallments;
                var row = Card(s, 0, 105 - i * 78, 464, 70, next ? "#FFF0C9" : "#FFFFFF", 0.8f);
                Flat(row, -60, 0, 300, 50, SaveData.DueDay[i] + ". gün", 28, "#1B1712", TextAnchor.MiddleLeft);
                Flat(row, 80, 0, 260, 50, paid ? "ÖDENDİ" : (next ? d.NextRemaining : SaveData.Amount[i]) + " ₺", 28, paid ? "#1F8A55" : "#1B1712", TextAnchor.MiddleRight);
            }
            if (!d.DebtDone)
            {
                var pay = Card(s, 0, -335, 464, 92, d.cash > 0 ? "#1F8A55" : "#A9A298", 1.2f);
                Flat(pay, 0, 0, 450, 80, "TAKSİT ÖDE  (kasa " + d.cash + " ₺)", 30);
                Tap(pay, () => { game.PayDebt(); RefreshHud(); DrawPhone(); });
            }
        }

        void MessageApp(Transform s)
        {
            var d = game.data;
            var list = new System.Collections.Generic.List<string[]>();
            list.Add(new[] { "Mahalle Bank", d.DebtDone ? "Borcunuz kapandı. Tebrikler!" : SaveData.DueDay[d.paidInstallments] + ". gün sonunda " + d.NextRemaining + " ₺ ödemeniz var." });
            if (d.meat < 10 || d.bread < 10) list.Add(new[] { "Toptancı", "Usta, et ve lavaş azalıyor. Sipariş vermeyi unutma." });
            list.Add(new[] { "Berber Cemal", d.reputation >= 60 ? "Döneri öve öve bitiremiyorlar, helal olsun!" : "Müşteriyi bekletme usta, laf oluyor." });
            list.Add(new[] { "Çaycı Yaşar", d.day == 1 ? "Hayırlı olsun komşu! İlk çaylar benden." : "Akşam kalabalık olur, dolabı doldur." });
            for (int i = 0; i < list.Count; i++)
            {
                var c = Card(s, 0, 240 - i * 155, 464, 140, "#FFFFFF", 1.1f);
                Flat(c, 0, 42, 420, 36, list[i][0], 27, "#C9661C", TextAnchor.MiddleLeft);
                Flat(c, 0, -20, 420, 80, list[i][1], 25, "#1B1712", TextAnchor.UpperLeft);
            }
        }
    }
}
