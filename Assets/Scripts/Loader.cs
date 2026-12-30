using UnityEngine;
using System.Collections.Generic;
using System.IO;

namespace UstaDoner
{
    // tools/ altindaki betiklerin urettigi .bytes modellerini yukler.
    public static class Loader
    {
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
        static readonly Dictionary<string, List<KeyValuePair<string, Mesh>>> world = new Dictionary<string, List<KeyValuePair<string, Mesh>>>();

        static Material WorldMat(string name)
        {
            if (mats.TryGetValue(name, out var m) && m != null) return m;
            var tex = Resources.Load<Texture2D>("Tex/tr/" + name);
            bool shiny = name.StartsWith("boya") || name.StartsWith("jant") || name == "krom" || name == "cam_arac" || name == "far";
            if (name == "cam_vitrin") m = new Material(Shader.Find("UstaDoner/Cam"));
            else if (shiny)
            {
                var b = Resources.Load<Material>("Base");
                m = b != null ? new Material(b) : new Material(Shader.Find("Standard"));
                m.mainTexture = tex;
                m.SetFloat("_Metallic", name.StartsWith("boya") ? 0.45f : 0.7f);
                m.SetFloat("_Glossiness", 0.82f);
            }
            else
            {
                m = new Material(Shader.Find("UstaDoner/Dunya"));
                m.mainTexture = tex;
                bool glow = name == "lamba" || name == "kor" || name.EndsWith("_isik") || name.StartsWith("tabela");
                m.SetFloat("_Glow", glow ? 0.45f : 0.07f);
            }
            return mats[name] = m;
        }

        static List<KeyValuePair<string, Mesh>> ReadWorld(string name)
        {
            if (world.TryGetValue(name, out var list)) return list;
            list = new List<KeyValuePair<string, Mesh>>();
            var asset = Resources.Load<TextAsset>("World/" + name);
            if (asset != null)
                using (var r = new BinaryReader(new MemoryStream(asset.bytes)))
                {
                    int groups = r.ReadInt32();
                    for (int g = 0; g < groups; g++)
                    {
                        string mat = new string(r.ReadChars(r.ReadByte()));
                        int n = r.ReadInt32();
                        var v = new Vector3[n]; var nm = new Vector3[n]; var uv = new Vector2[n];
                        for (int i = 0; i < n; i++)
                        {
                            v[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                            nm[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                            uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                        }
                        var tri = new int[r.ReadInt32()];
                        for (int i = 0; i < tri.Length; i++) tri[i] = r.ReadInt32();
                        var mesh = new Mesh();
                        if (n > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                        mesh.vertices = v; mesh.normals = nm; mesh.uv = uv; mesh.triangles = tri;
                        list.Add(new KeyValuePair<string, Mesh>(mat, mesh));
                    }
                }
            return world[name] = list;
        }

        public static Transform Model(Transform parent, string name, Vector3 pos, float rotY)
        {
            var root = new GameObject(name).transform;
            root.SetParent(parent, false);
            root.localPosition = pos;
            root.localRotation = Quaternion.Euler(0, rotY, 0);
            foreach (var part in ReadWorld(name))
            {
                var g = new GameObject(part.Key, typeof(MeshFilter), typeof(MeshRenderer));
                g.transform.SetParent(root, false);
                g.GetComponent<MeshFilter>().sharedMesh = part.Value;
                var mr = g.GetComponent<MeshRenderer>();
                mr.sharedMaterial = WorldMat(part.Key);
                if (part.Key == "cam_vitrin") mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            return root;
        }
    }
}
