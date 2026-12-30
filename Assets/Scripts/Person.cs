using UnityEngine;
using System.Collections.Generic;
using System.IO;

namespace UstaDoner
{
    // Resimden uretilen karakter: parcalari kodla canlandirilir.
    public class Person : MonoBehaviour
    {
        public enum Pose { Idle, Walk, Sit, Carry, CarryWalk }
        public Pose pose;
        public float Height { get; private set; }

        class Part { public string name; public Vector3 pivot; public Mesh mesh; }
        class Data { public float height; public List<Part> parts; public Material mat; }
        static readonly Dictionary<string, Data> cache = new Dictionary<string, Data>();

        readonly Dictionary<string, Transform> bones = new Dictionary<string, Transform>();
        Transform body;
        float phase, hip;
        bool longSkirt;

        static Data Load(string name)
        {
            if (cache.TryGetValue(name, out var d)) return d;
            d = new Data { parts = new List<Part>() };
            var asset = Resources.Load<TextAsset>("Char/" + name);
            using (var r = new BinaryReader(new MemoryStream(asset.bytes)))
            {
                d.height = r.ReadSingle();
                int count = r.ReadInt32();
                for (int p = 0; p < count; p++)
                {
                    var part = new Part { name = new string(r.ReadChars(r.ReadByte())) };
                    part.pivot = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    int n = r.ReadInt32();
                    var v = new Vector3[n]; var nm = new Vector3[n]; var uv = new Vector2[n];
                    for (int i = 0; i < n; i++) v[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    for (int i = 0; i < n; i++) nm[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    for (int i = 0; i < n; i++) uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                    var tri = new int[r.ReadInt32()];
                    for (int i = 0; i < tri.Length; i++) tri[i] = r.ReadUInt16();
                    part.mesh = new Mesh { vertices = v, normals = nm, uv = uv, triangles = tri };
                    d.parts.Add(part);
                }
            }
            var tex = Resources.Load<Texture2D>("Char/" + name);
            d.mat = new Material(Shader.Find("UstaDoner/Karakter")) { mainTexture = tex };
            return cache[name] = d;
        }

        public static Person Create(Transform parent, string name)
        {
            var root = new GameObject(name);
            root.transform.SetParent(parent, false);
            var p = root.AddComponent<Person>();
            var d = Load(name);
            p.Height = d.height;
            p.body = new GameObject("Beden").transform;
            p.body.SetParent(root.transform, false);
            foreach (var part in d.parts)
            {
                var g = new GameObject(part.name, typeof(MeshFilter), typeof(MeshRenderer));
                g.GetComponent<MeshFilter>().sharedMesh = part.mesh;
                g.GetComponent<MeshRenderer>().sharedMaterial = d.mat;
                p.bones[part.name] = g.transform;
            }
            var pivots = new Dictionary<string, Vector3>();
            foreach (var part in d.parts) pivots[part.name] = part.pivot;
            foreach (var part in d.parts)
            {
                var t = p.bones[part.name];
                string above = part.name == "baldirSag" ? "bacakSag" : part.name == "baldirSol" ? "bacakSol" : null;
                if (above != null && p.bones.ContainsKey(above))
                {
                    t.SetParent(p.bones[above], false);
                    t.localPosition = part.pivot - pivots[above];
                }
                else { t.SetParent(p.body, false); t.localPosition = part.pivot; }
            }
            p.hip = pivots["govde"].y;
            p.longSkirt = !p.bones.ContainsKey("baldirSag");
            p.phase = Random.value * 6;
            return p;
        }

        public void Visible(bool on) => body.gameObject.SetActive(on);

        void Set(string name, float x, float z = 0)
        {
            if (bones.TryGetValue(name, out var t)) t.localRotation = Quaternion.Slerp(t.localRotation, Quaternion.Euler(x, 0, z), 14 * Time.deltaTime);
        }

        void LateUpdate()
        {
            bool walk = pose == Pose.Walk || pose == Pose.CarryWalk;
            bool carry = pose == Pose.Carry || pose == Pose.CarryWalk;
            phase += Time.deltaTime * (walk ? 8.5f : 2f);
            float s = Mathf.Sin(phase);
            float bob = walk ? Mathf.Abs(Mathf.Cos(phase)) * 0.035f : s * 0.006f;
            float y = pose == Pose.Sit ? 0.48f - hip : bob;
            body.localPosition = new Vector3(0, y, 0);
            if (pose == Pose.Sit)
            {
                float leg = longSkirt ? 0 : -85;
                Set("bacakSag", leg); Set("bacakSol", leg); Set("baldirSag", 80); Set("baldirSol", 80);
                Set("kolSag", -30, -9); Set("kolSol", -30, 9);
                return;
            }
            float stride = walk ? (longSkirt ? 16 : 30) : 0;
            Set("bacakSag", s * stride); Set("bacakSol", -s * stride);
            Set("baldirSag", walk ? Mathf.Max(0, Mathf.Cos(phase)) * -0f + Mathf.Max(0, -Mathf.Cos(phase)) * 45 : 0);
            Set("baldirSol", walk ? Mathf.Max(0, Mathf.Cos(phase)) * 45 : 0);
            if (carry) { Set("kolSag", -52, -12); Set("kolSol", -52, 12); }
            else
            {
                float arm = walk ? 26 : 0;
                Set("kolSag", -s * arm, -11); Set("kolSol", s * arm, 11);
            }
        }
    }
}
