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

        public void Refresh()
        {
            jarLabel.text = pickle > 0 ? "" : "TURŞU BİTTİ!";
            jarFill.localScale = new Vector3(0.22f, 0.02f + 0.03f * pickle, 0.22f);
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
        public Transform spit;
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

            // Zemin, kaldirim, cadde
            Art.Box(root, new Vector3(0, -0.3f, -3), new Vector3(60, 0.4f, 34), "#7FA05A");
            Art.Box(root, new Vector3(0, -0.12f, -7), new Vector3(60, 0.1f, 4), "#C9BFAE");
            Art.Box(root, new Vector3(0, -0.1f, -12), new Vector3(60, 0.1f, 6), "#4A4A52");
            for (int i = -14; i <= 14; i++) Art.Box(root, new Vector3(i * 2, -0.04f, -12), new Vector3(1, 0.02f, 0.15f), "#EDE6D0");
            for (int x = -7; x < 7; x++)
                for (int z = -5; z < 5; z++)
                    Art.Box(root, new Vector3(x + 0.5f, -0.06f, z + 0.5f), new Vector3(1, 0.1f, 1), (x + z) % 2 == 0 ? "#E9D9B8" : "#D8C49C");

            // Dukkan duvarlari ve tabela
            Solid(0, 1.5f, 5.1f, 14.4f, 3, 0.2f, "#B5462F");
            Solid(-7.1f, 0.8f, 0, 0.2f, 1.6f, 10, "#C9573C");
            Solid(7.1f, 0.8f, 0, 0.2f, 1.6f, 10, "#C9573C");
            Solid(-4.4f, 0.3f, -5, 5.2f, 0.6f, 0.2f, "#8E1F17");
            Solid(4.4f, 0.3f, -5, 5.2f, 0.6f, 0.2f, "#8E1F17");
            Art.Box(root, new Vector3(0, 2.6f, 4.95f), new Vector3(6, 0.9f, 0.1f), "#FFC83D");
            Art.Label(root, new Vector3(0, 2.6f, 4.85f), "USTA DÖNER", 0.11f, Art.Hex("#3A130C"));

            // Doner ocagi
            Solid(-4.5f, 0.45f, 3.9f, 2.2f, 0.9f, 1.1f, "#9AA5B1");
            Art.Box(root, new Vector3(-4.5f, 1.8f, 4.4f), new Vector3(1.4f, 1.8f, 0.2f), "#E2602C");
            spit = new GameObject("Sis").transform;
            spit.SetParent(root, false);
            spit.localPosition = new Vector3(-4.5f, 1.8f, 3.8f);
            Art.Shape(PrimitiveType.Cylinder, spit, Vector3.zero, new Vector3(0.08f, 1f, 0.08f), "#8D99A6");
            for (int i = 0; i < 6; i++)
            {
                float r = 0.5f + i * 0.08f;
                Art.Shape(PrimitiveType.Cylinder, spit, new Vector3(0, -0.6f + i * 0.24f, 0), new Vector3(r, 0.12f, r), i % 2 == 0 ? "#B85C1E" : "#9C4A18");
            }
            Art.Box(spit, new Vector3(0.3f, 0, 0), new Vector3(0.1f, 1.2f, 0.1f), "#7A3310");
            Add(Kind.Grill, new Vector3(-4.5f, 0, 2.9f), "OCAK");

            // Icecek dolabi
            Solid(4.8f, 1.1f, 4.4f, 1.8f, 2.2f, 0.9f, "#D7263D");
            Art.Box(root, new Vector3(4.8f, 1.2f, 3.92f), new Vector3(1.5f, 1.7f, 0.05f), "#BFE6F5");
            string[] bottle = { "#FFFFFF", "#7B1E3A", "#2B1B17" };
            for (int r = 0; r < 3; r++)
                for (int i = 0; i < 5; i++)
                    Art.Shape(PrimitiveType.Cylinder, root, new Vector3(4.25f + i * 0.28f, 0.65f + r * 0.55f, 3.86f), new Vector3(0.16f, 0.18f, 0.08f), bottle[r]);
            Add(Kind.Fridge, new Vector3(4.8f, 0, 3.2f), "İÇECEK");

            // Tursu bidonu ve cop
            Art.Shape(PrimitiveType.Cylinder, root, new Vector3(2, 0.6f, 4.3f), new Vector3(1, 0.6f, 1), "#5B8C3A");
            Block(2, 4.3f, 1, 1);
            Add(Kind.PickleBarrel, new Vector3(2, 0, 3.3f), "TURŞU");
            Art.Shape(PrimitiveType.Cylinder, root, new Vector3(-1.5f, 0.45f, 4.4f), new Vector3(0.7f, 0.45f, 0.7f), "#444C56");
            Block(-1.5f, 4.4f, 0.7f, 0.7f);
            Add(Kind.Trash, new Vector3(-1.5f, 0, 3.6f), "ÇÖP");

            MakeTable(new Vector3(-4, 0, -1.2f));
            MakeTable(new Vector3(0, 0, 0.8f));
            MakeTable(new Vector3(4, 0, -1.2f));

            // Komsu esnaf, kilitli subeler, banklar
            Shop(-11, "BERBER", "#3E7CB1"); Shop(-17, "ÇAY OCAĞI", "#1F6B45");
            Shop(11, "BAKKAL", "#D98E04"); Shop(17, "ÇARŞI ŞUBESİ\nSATILIK", "#6C6F7F");
            for (int i = -1; i <= 1; i += 2)
            {
                Art.Box(root, new Vector3(i * 10, 0.35f, -6), new Vector3(2, 0.15f, 0.6f), "#8B5A2B");
                Block(i * 10, -6, 2, 0.6f);
                Art.Shape(PrimitiveType.Cylinder, root, new Vector3(i * 14, 0.8f, -6), new Vector3(0.3f, 0.8f, 0.3f), "#6B4423");
                Art.Shape(PrimitiveType.Sphere, root, new Vector3(i * 14, 2.2f, -6), Vector3.one * 1.8f, "#4F8A3C");
                Block(i * 14, -6, 0.4f, 0.4f);
            }
            MakeCar(-10, -11, 5, "#E63946"); MakeCar(12, -13.5f, -4, "#457B9D");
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
            Art.Box(root, p + new Vector3(0, 0.75f, 0), new Vector3(1.5f, 0.1f, 1.1f), "#A86B32");
            Art.Box(root, p + new Vector3(0, 0.37f, 0), new Vector3(0.2f, 0.74f, 0.2f), "#6B4423");
            Art.Box(root, p + new Vector3(0, 0.3f, 1f), new Vector3(0.6f, 0.6f, 0.6f), "#8E1F17");
            t.jarFill = Art.Shape(PrimitiveType.Cylinder, root, p + new Vector3(0.5f, 0.95f, -0.25f), Vector3.one, "#6FAE3C").transform;
            t.jarLabel = Art.Label(root, p + new Vector3(0, 1.1f, -0.7f), "", 0.04f, Art.Hex("#B00020"));
            t.Refresh();
            Block(p.x, p.z, 1.5f, 1.1f);
            tables.Add(t);
            stations.Add(new Station { kind = Kind.Table, pos = p, table = t });
        }

        void Shop(float x, string name, string color)
        {
            Solid(x, 1.5f, 2, 5, 3, 4, color);
            Art.Box(root, new Vector3(x, 1.9f, -0.05f), new Vector3(4.4f, 0.9f, 0.1f), "#FFF3D6");
            Art.Label(root, new Vector3(x, 1.9f, -0.15f), name, 0.06f, Art.Hex("#3A130C"));
            Art.Box(root, new Vector3(x, 0.7f, -0.02f), new Vector3(1, 1.4f, 0.05f), "#3A2218");
        }

        void MakeCar(float x, float z, float speed, string color)
        {
            var c = new GameObject("Araba");
            c.transform.SetParent(root, false);
            c.transform.localPosition = new Vector3(x, 0, z);
            Art.Box(c.transform, new Vector3(0, 0.5f, 0), new Vector3(2.4f, 0.6f, 1.2f), color);
            Art.Box(c.transform, new Vector3(0, 1f, 0), new Vector3(1.2f, 0.5f, 1.1f), "#BFE6F5");
            for (int i = -1; i <= 1; i += 2)
                for (int j = -1; j <= 1; j += 2)
                    Art.Box(c.transform, new Vector3(i * 0.8f, 0.2f, j * 0.6f), new Vector3(0.45f, 0.45f, 0.2f), "#1B1B1F");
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
