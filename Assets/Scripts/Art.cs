using UnityEngine;
using System.Collections.Generic;

namespace UstaDoner
{
    // Kodla uretilen gorseller, sekiller ve sesler.
    public static class Art
    {
        static readonly Dictionary<Color, Material> mats = new Dictionary<Color, Material>();
        static Font font;
        public static Font Font => font != null ? font : (font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"));

        public static Color Hex(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }

        public static Material Mat(Color c)
        {
            if (mats.TryGetValue(c, out var m)) return m;
            var b = Resources.Load<Material>("Base");
            m = b != null ? new Material(b) : new Material(Shader.Find("Standard"));
            m.color = c; m.SetFloat("_Glossiness", 0.1f);
            return mats[c] = m;
        }

        public static GameObject Shape(PrimitiveType t, Transform parent, Vector3 pos, Vector3 scale, string color)
        {
            var g = GameObject.CreatePrimitive(t);
            Object.Destroy(g.GetComponent<Collider>());
            g.transform.SetParent(parent, false);
            g.transform.localPosition = pos;
            g.transform.localScale = scale;
            g.GetComponent<Renderer>().sharedMaterial = Mat(Hex(color));
            return g;
        }
        public static GameObject Box(Transform p, Vector3 pos, Vector3 size, string color) => Shape(PrimitiveType.Cube, p, pos, size, color);

        public static TextMesh Label(Transform parent, Vector3 pos, string text, float size, Color color)
        {
            var g = new GameObject("Yazi");
            g.transform.SetParent(parent, false);
            g.transform.localPosition = pos;
            var t = g.AddComponent<TextMesh>();
            t.font = Font; t.text = text; t.color = color;
            t.fontSize = 64; t.characterSize = size;
            t.anchor = TextAnchor.MiddleCenter; t.alignment = TextAlignment.Center;
            g.GetComponent<MeshRenderer>().sharedMaterial = Font.material;
            return t;
        }

        public static Transform Person(Transform parent, string name, string shirt, bool chef)
        {
            var root = new GameObject(name).transform;
            root.SetParent(parent, false);
            Shape(PrimitiveType.Capsule, root, new Vector3(0, 0.75f, 0), new Vector3(0.65f, 0.55f, 0.5f), shirt);
            Box(root, new Vector3(-0.16f, 0.18f, 0), new Vector3(0.2f, 0.36f, 0.24f), "#33415C");
            Box(root, new Vector3(0.16f, 0.18f, 0), new Vector3(0.2f, 0.36f, 0.24f), "#33415C");
            Shape(PrimitiveType.Sphere, root, new Vector3(0, 1.55f, 0), Vector3.one * 0.5f, "#E8B48A");
            Box(root, new Vector3(-0.1f, 1.6f, 0.23f), Vector3.one * 0.07f, "#201410");
            Box(root, new Vector3(0.1f, 1.6f, 0.23f), Vector3.one * 0.07f, "#201410");
            Box(root, new Vector3(0, 1.45f, 0.24f), new Vector3(0.26f, 0.06f, 0.06f), "#3A2218");
            if (chef)
            {
                Shape(PrimitiveType.Cylinder, root, new Vector3(0, 1.88f, 0), new Vector3(0.38f, 0.14f, 0.38f), "#FFFFFF");
                Box(root, new Vector3(0, 0.7f, 0.26f), new Vector3(0.42f, 0.6f, 0.04f), "#FFF3D6");
            }
            else Shape(PrimitiveType.Sphere, root, new Vector3(0, 1.72f, -0.04f), new Vector3(0.52f, 0.28f, 0.52f), "#3A2218");
            return root;
        }

        public static Sprite Circle()
        {
            var t = new Texture2D(128, 128, TextureFormat.RGBA32, false);
            for (int y = 0; y < 128; y++)
                for (int x = 0; x < 128; x++)
                {
                    float d = Vector2.Distance(new Vector2(x, y), new Vector2(63.5f, 63.5f));
                    t.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01(63 - d)));
                }
            t.Apply();
            return Sprite.Create(t, new Rect(0, 0, 128, 128), Vector2.one * 0.5f, 100);
        }

        // 0 mutlu, 1 sikilmis, 2 ofkeli
        public static Sprite Face(int mood)
        {
            var t = new Texture2D(128, 128, TextureFormat.RGBA32, false);
            Color skin = mood == 0 ? Hex("#FFD54A") : mood == 1 ? Hex("#FFA63D") : Hex("#F0553B");
            Color ink = Hex("#3A130C");
            for (int y = 0; y < 128; y++)
                for (int x = 0; x < 128; x++)
                {
                    float d = Vector2.Distance(new Vector2(x, y), new Vector2(64, 64));
                    Color c = d > 62 ? Color.clear : d > 55 ? ink : skin;
                    if (Vector2.Distance(new Vector2(x, y), new Vector2(44, 76)) < 8) c = ink;
                    if (Vector2.Distance(new Vector2(x, y), new Vector2(84, 76)) < 8) c = ink;
                    float dx = x - 64f;
                    if (Mathf.Abs(dx) < 28)
                    {
                        float my = mood == 0 ? 34 + dx * dx / 60f : mood == 1 ? 40 : 46 - dx * dx / 55f;
                        if (Mathf.Abs(y - my) < 4) c = ink;
                    }
                    if (mood == 2 && Mathf.Abs(dx) > 10 && Mathf.Abs(dx) < 34 && Mathf.Abs(y - (84 + Mathf.Abs(dx) * 0.45f)) < 3.5f) c = ink;
                    t.SetPixel(x, y, c);
                }
            t.Apply();
            return Sprite.Create(t, new Rect(0, 0, 128, 128), Vector2.one * 0.5f, 100);
        }

        public static AudioClip Tone(float freq, float seconds)
        {
            int n = (int)(44100 * seconds);
            var data = new float[n];
            for (int i = 0; i < n; i++)
                data[i] = Mathf.Sin(2 * Mathf.PI * freq * i / 44100f) * 0.35f * (1f - (float)i / n);
            var clip = AudioClip.Create("ton", n, 1, 44100, false);
            clip.SetData(data, 0);
            return clip;
        }
    }
}
