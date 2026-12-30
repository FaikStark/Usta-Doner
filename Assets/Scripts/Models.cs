using UnityEngine;
using System.Collections.Generic;

namespace UstaDoner
{
    // Hazir 3D modelleri yukler, boyutlandirir ve yerlestirir.
    public static class Models
    {
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        static Material PackMat(string pack)
        {
            if (mats.TryGetValue(pack, out var m) && m != null) return m;
            var b = Resources.Load<Material>("Base");
            m = b != null ? new Material(b) : new Material(Shader.Find("Standard"));
            m.color = Color.white;
            m.mainTexture = Resources.Load<Texture2D>("Tex/" + pack);
            m.SetFloat("_Glossiness", 0.08f);
            return mats[pack] = m;
        }

        // size: byHeight ise yukseklik, degilse en genis yatay olcu. pos: modelin taban ortasi.
        public static GameObject Place(Transform parent, string name, Vector3 pos, float rotY, bool byHeight, float size)
        {
            var root = new GameObject(name);
            root.transform.SetParent(parent, false);
            var prefab = Resources.Load<GameObject>("Models/" + name);
            if (prefab == null) { Debug.LogWarning("Model yok: " + name); root.transform.position = pos; return root; }
            var model = Object.Instantiate(prefab, root.transform);
            model.transform.localRotation = Quaternion.Euler(0, rotY, 0) * model.transform.localRotation;

            var mat = PackMat(name.Substring(0, name.IndexOf('/')));
            var renderers = model.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) return root;
            foreach (var r in renderers)
            {
                var list = new Material[r.sharedMaterials.Length];
                for (int i = 0; i < list.Length; i++) list[i] = mat;
                r.sharedMaterials = list;
            }

            var bounds = Measure(renderers);
            float current = byHeight ? bounds.size.y : Mathf.Max(bounds.size.x, bounds.size.z);
            if (current > 0.0001f) model.transform.localScale *= size / current;
            bounds = Measure(renderers);
            var offset = new Vector3(bounds.center.x, bounds.min.y, bounds.center.z) - root.transform.position;
            model.transform.position -= offset;
            root.transform.position = pos;
            return root;
        }

        static Bounds Measure(Renderer[] renderers)
        {
            var b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            return b;
        }

        public static Transform Person(Transform parent, string model, bool chef)
        {
            var root = new GameObject(chef ? "Usta" : "Musteri").transform;
            root.SetParent(parent, false);
            Place(root, "people/" + model, Vector3.zero, 0, true, 1.7f);
            if (chef)
            {
                Art.Shape(PrimitiveType.Cylinder, root, new Vector3(0, 1.75f, 0), new Vector3(0.5f, 0.08f, 0.5f), "#FFFFFF");
                Art.Shape(PrimitiveType.Sphere, root, new Vector3(0, 1.95f, 0), new Vector3(0.62f, 0.34f, 0.62f), "#FFFFFF");
                Art.Box(root, new Vector3(0, 0.46f, 0.25f), new Vector3(0.4f, 0.42f, 0.05f), "#FFF3D6");
            }
            Anim(root, "idle");
            return root;
        }

        public static void Anim(Transform person, string clip)
        {
            var a = person.GetComponentInChildren<Animation>();
            if (a == null) return;
            foreach (AnimationState s in a)
                if (s.name == clip || s.name.EndsWith("|" + clip))
                {
                    s.wrapMode = WrapMode.Loop;
                    if (!a.IsPlaying(s.name)) a.CrossFade(s.name, 0.2f);
                    return;
                }
        }

        // Puruzlu, dokulu doner kutlesi (torna mesh).
        public static GameObject Doner(Transform parent)
        {
            const int rings = 30, seg = 32;
            var verts = new Vector3[(rings + 1) * (seg + 1) + 2];
            var uv = new Vector2[verts.Length];
            var tris = new List<int>();
            for (int i = 0; i <= rings; i++)
                for (int j = 0; j <= seg; j++)
                {
                    float t = (float)i / rings, a = 2 * Mathf.PI * j / seg;
                    float wobble = (Mathf.PerlinNoise((j % seg) * 0.55f, i * 0.7f) - 0.5f) * 0.09f;
                    float r = Mathf.Lerp(0.24f, 0.5f, t) + wobble + (i % 4 == 0 ? -0.025f : 0);
                    if (i == 0 || i == rings) r *= 0.82f;
                    int k = i * (seg + 1) + j;
                    verts[k] = new Vector3(Mathf.Cos(a) * r, t * 1.45f - 0.72f, Mathf.Sin(a) * r);
                    uv[k] = new Vector2((float)j / seg, t);
                }
            for (int i = 0; i < rings; i++)
                for (int j = 0; j < seg; j++)
                {
                    int k = i * (seg + 1) + j, up = k + seg + 1;
                    tris.AddRange(new[] { k, up, k + 1, k + 1, up, up + 1 });
                }
            int bottom = verts.Length - 2, top = verts.Length - 1;
            verts[bottom] = new Vector3(0, -0.72f, 0); verts[top] = new Vector3(0, 0.73f, 0);
            uv[bottom] = new Vector2(0.5f, 0.1f); uv[top] = new Vector2(0.5f, 0.9f);
            for (int j = 0; j < seg; j++)
            {
                tris.AddRange(new[] { bottom, j, j + 1 });
                int k = rings * (seg + 1) + j;
                tris.AddRange(new[] { top, k + 1, k });
            }
            var mesh = new Mesh { vertices = verts, uv = uv, triangles = tris.ToArray() };
            mesh.RecalculateNormals();

            var tex = new Texture2D(256, 256, TextureFormat.RGB24, true);
            Color dark = Art.Hex("#6E2A0C"), mid = Art.Hex("#B4591F"), light = Art.Hex("#E59A45");
            for (int y = 0; y < 256; y++)
                for (int x = 0; x < 256; x++)
                {
                    float n = Mathf.PerlinNoise(x * 0.05f, y * 0.14f) * 0.75f + Mathf.PerlinNoise(x * 0.19f, y * 0.23f) * 0.35f;
                    var c = n < 0.55f ? Color.Lerp(dark, mid, Mathf.InverseLerp(0.3f, 0.55f, n)) : Color.Lerp(mid, light, Mathf.InverseLerp(0.55f, 0.8f, n));
                    tex.SetPixel(x, y, c);
                }
            tex.Apply();
            var b = Resources.Load<Material>("Base");
            var mat = b != null ? new Material(b) : new Material(Shader.Find("Standard"));
            mat.color = Color.white; mat.mainTexture = tex; mat.SetFloat("_Glossiness", 0.35f);

            var g = new GameObject("Doner", typeof(MeshFilter), typeof(MeshRenderer));
            g.transform.SetParent(parent, false);
            g.GetComponent<MeshFilter>().sharedMesh = mesh;
            g.GetComponent<MeshRenderer>().sharedMaterial = mat;
            return g;
        }
    }
}
