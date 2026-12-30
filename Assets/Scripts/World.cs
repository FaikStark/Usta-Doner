using UnityEngine;
using System.Collections.Generic;

namespace UstaDoner
{
    public enum Kind { Grill, Fridge, PickleBarrel, Trash, Table }

    public class Station
    {
        public Kind kind;
        public Vector3 pos;
        public Table table;
    }

    public class Table
    {
        public Vector3 pos;
        public int pickle = 5;
        public Customer customer;
        public TextMesh jarLabel;
        public Transform jarFill;
        public GameObject plate;

        public void Refresh()
        {
            jarLabel.text = pickle > 0 ? "" : "TURŞU BİTTİ!";
            jarFill.localScale = new Vector3(0.26f, 0.008f + 0.012f * pickle, 0.26f);
        }
    }

    public class Car : MonoBehaviour
    {
        public float speed;
        void Update()
        {
            var p = transform.position;
            p.x += speed * Time.deltaTime;
            if (p.x > 28) p.x = -28;
            if (p.x < -28) p.x = 28;
            transform.position = p;
        }
    }

    public class World
    {
        public readonly List<Station> stations = new List<Station>();
        public readonly List<Table> tables = new List<Table>();
        public readonly List<Rect> blocks = new List<Rect>(); // x-z duzleminde engeller
        public Transform spit, meat;
        Transform root;

        void Block(float x, float z, float w, float d) => blocks.Add(new Rect(x - w / 2, z - d / 2, w, d));

        void Solid(float x, float y, float z, float w, float h, float d, string color)
        {
            Art.Box(root, new Vector3(x, y, z), new Vector3(w, h, d), color);
            Block(x, z, w, d);
        }

        public World(Transform parent)
        {
            root = new GameObject("Mahalle").transform;
            root.SetParent(parent, false);
            LoadLayout();

            // Engeller (gorseller layout.txt dosyasindan gelir)
            Block(0, 5.1f, 14.4f, 0.3f);
            Block(-7.1f, 0, 0.3f, 10.2f); Block(7.1f, 0, 0.3f, 10.2f);
            Block(-4.4f, -5, 5.2f, 0.3f); Block(4.4f, -5, 5.2f, 0.3f);
            Block(-6.2f, 4.1f, 1.25f, 1); Block(-4.5f, 3.9f, 2, 1.1f); Block(-3, 4.1f, 1.25f, 1);
            Block(2, 4.1f, 1.3f, 1); Block(-1.5f, 4.35f, 0.8f, 0.8f); Block(4.8f, 4.4f, 1.9f, 1);
            for (int i = -1; i <= 1; i += 2)
            {
                Block(i * 6.45f, -4.35f, 0.7f, 0.7f); Block(i * 6.4f, 2.4f, 0.8f, 0.8f);
                Block(i * 10.6f, 2, 5.2f, 5.2f); Block(i * 16.2f, 2, 5.2f, 5.2f);
                Block(i * 9.8f, -6, 1.8f, 0.7f); Block(i * 8.3f, -8.4f, 0.3f, 0.3f);
            }

            // Doner sisi
            spit = new GameObject("Sis").transform;
            spit.SetParent(root, false);
            spit.localPosition = new Vector3(-4.5f, 1.75f, 3.85f);
            Art.Shape(PrimitiveType.Cylinder, spit, Vector3.zero, new Vector3(0.07f, 1f, 0.07f), "#8D99A6");
            meat = Models.Doner(spit).transform;
            Art.Shape(PrimitiveType.Sphere, spit, new Vector3(0, 1.03f, 0), Vector3.one * 0.14f, "#D5DCE3");

            Add(Kind.Grill, new Vector3(-4.5f, 0, 2.9f), "OCAK");
            Add(Kind.Fridge, new Vector3(4.8f, 0, 3.2f), "İÇECEK");
            Add(Kind.PickleBarrel, new Vector3(2, 0, 3.1f), "TURŞU");
            Add(Kind.Trash, new Vector3(-1.5f, 0, 3.5f), "ÇÖP");

            MakeTable(new Vector3(-4, 0, -1.2f));
            MakeTable(new Vector3(0, 0, 0.8f));
            MakeTable(new Vector3(4, 0, -1.2f));

            Art.Label(root, new Vector3(0, 3.25f, 4.66f), "USTA DÖNER", 0.11f, Art.Hex("#3A130C"));
            Sign(-10.6f, "BERBER"); Sign(-16.2f, "ÇAY OCAĞI"); Sign(10.6f, "BAKKAL"); Sign(16.2f, "ÇARŞI ŞUBESİ\nSATILIK");

            MakeCar("car_sedan", -10, -11, 5); MakeCar("car_taxi", 12, -13.2f, -4); MakeCar("car_hatchback", 6, -11, 6);
        }

        void Sign(float x, string name) => Art.Label(root, new Vector3(x, 2.35f, -0.97f), name, 0.06f, Color.white);

        void LoadLayout()
        {
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            var text = Resources.Load<TextAsset>("layout");
            foreach (var line in text.text.Split('\n'))
            {
                var a = line.Trim().Split(' ');
                if (a.Length < 7) continue;
                float F(int i) => float.Parse(a[i], inv);
                var pos = new Vector3(F(1), F(2), F(3));
                if (a[0] == "box") Art.Box(root, pos, new Vector3(F(4), F(5), F(6)), a[7]);
                else if (a[0] == "cyl") Art.Shape(PrimitiveType.Cylinder, root, pos, new Vector3(F(4), F(5), F(6)), a[7]);
                else Models.Place(root, a[0], pos, F(4), a[5] == "h", F(6));
            }
        }

        void Add(Kind kind, Vector3 pos, string label)
        {
            stations.Add(new Station { kind = kind, pos = pos });
            var t = Art.Label(root, pos + new Vector3(0, 0.05f, -0.3f), label, 0.05f, Art.Hex("#3A130C"));
            t.transform.localRotation = Quaternion.Euler(90, 0, 0);
        }

        void MakeTable(Vector3 p)
        {
            var t = new Table { pos = p };
            Models.Place(root, "furn/table_medium", p, 0, false, 1.5f);
            Models.Place(root, "rest/chair_A", p + new Vector3(0, 0, 1.05f), 180, true, 1.1f);
            Models.Place(root, "rest/bowl_small", p + new Vector3(0.45f, 0.75f, -0.3f), 0, false, 0.36f);
            t.jarFill = Art.Shape(PrimitiveType.Cylinder, root, p + new Vector3(0.45f, 0.86f, -0.3f), Vector3.one, "#6FAE3C").transform;
            t.jarLabel = Art.Label(root, p + new Vector3(0, 1.2f, -0.8f), "", 0.04f, Art.Hex("#B00020"));
            t.Refresh();
            Block(p.x, p.z, 1.5f, 1.3f);
            tables.Add(t);
            stations.Add(new Station { kind = Kind.Table, pos = p, table = t });
        }

        void MakeCar(string model, float x, float z, float speed)
        {
            var c = Models.Place(root, "city/" + model, new Vector3(x, 0, z), speed > 0 ? 90 : 270, false, 3f);
            c.AddComponent<Car>().speed = speed;
        }

        public bool Blocked(Vector3 p, float r)
        {
            if (p.x < -20 || p.x > 20 || p.z < -14 || p.z > 4.7f) return true;
            foreach (var b in blocks)
                if (p.x > b.xMin - r && p.x < b.xMax + r && p.z > b.yMin - r && p.z < b.yMax + r) return true;
            return false;
        }
    }
}
