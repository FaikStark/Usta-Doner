using UnityEngine;

namespace UstaDoner
{
    // Elde tasinan tepsi, doner, icecek, tursu kabi ve bicak.
    public class Carried : MonoBehaviour
    {
        GameObject tray, jar, knife, hands;
        readonly GameObject[] wraps = new GameObject[Game.MaxDoner];
        readonly GameObject[] bottles = new GameObject[Game.MaxDrink];

        static GameObject Cyl(Transform p, Vector3 pos, float d, float h, string color) =>
            Art.Shape(PrimitiveType.Cylinder, p, pos, new Vector3(d, h / 2, d), color);

        public static Carried Create()
        {
            var c = new GameObject("Elde").AddComponent<Carried>();
            var root = c.transform;
            c.tray = new GameObject("Tepsi");
            var t = c.tray.transform;
            t.SetParent(root, false);
            Art.Box(t, Vector3.zero, new Vector3(0.56f, 0.025f, 0.34f), "#B9C2CC");
            Art.Box(t, new Vector3(0, 0.018f, 0.165f), new Vector3(0.56f, 0.03f, 0.015f), "#8D99A6");
            Art.Box(t, new Vector3(0, 0.018f, -0.165f), new Vector3(0.56f, 0.03f, 0.015f), "#8D99A6");
            for (int i = 0; i < c.wraps.Length; i++)
            {
                var w = c.wraps[i] = new GameObject("Durum");
                w.transform.SetParent(t, false);
                w.transform.localPosition = new Vector3(-0.19f + i * 0.13f, 0.055f, -0.06f);
                w.transform.localRotation = Quaternion.Euler(90, 0, 8);
                Cyl(w.transform, Vector3.zero, 0.075f, 0.19f, "#E8C689");
                Cyl(w.transform, new Vector3(0, 0.1f, 0), 0.062f, 0.025f, "#8A3D14");
                Cyl(w.transform, new Vector3(0, -0.055f, 0), 0.082f, 0.085f, "#F4F1EA");
            }
            for (int i = 0; i < c.bottles.Length; i++)
            {
                var b = c.bottles[i] = new GameObject("Icecek");
                b.transform.SetParent(t, false);
                b.transform.localPosition = new Vector3(-0.17f + i * 0.14f, 0.012f, 0.09f);
            }
            c.jar = new GameObject("Kavanoz");
            c.jar.transform.SetParent(t, false);
            c.jar.transform.localPosition = new Vector3(0.21f, 0.015f, 0.03f);
            Cyl(c.jar.transform, new Vector3(0, 0.07f, 0), 0.12f, 0.14f, "#6FAE3C");
            Cyl(c.jar.transform, new Vector3(0, 0.15f, 0), 0.13f, 0.025f, "#D92B2B");

            c.hands = new GameObject("Eller");
            c.hands.transform.SetParent(root, false);
            for (int s = -1; s <= 1; s += 2)
            {
                var arm = Cyl(c.hands.transform, new Vector3(s * 0.31f, -0.05f, -0.2f), 0.09f, 0.3f, "#F2F0EA");
                arm.transform.localRotation = Quaternion.Euler(80, -s * 12, 0);
                Art.Shape(PrimitiveType.Sphere, c.hands.transform, new Vector3(s * 0.285f, -0.02f, -0.03f), new Vector3(0.09f, 0.06f, 0.12f), "#D99B72");
            }
            c.knife = new GameObject("Bicak");
            c.knife.transform.SetParent(root, false);
            Art.Box(c.knife.transform, new Vector3(0, 0, 0.2f), new Vector3(0.012f, 0.05f, 0.34f), "#DDE3EA");
            Art.Box(c.knife.transform, new Vector3(0, 0, -0.01f), new Vector3(0.03f, 0.045f, 0.11f), "#2B1A12");
            return c;
        }

        static readonly string[] drinkColor = { "#F7F7F2", "#7B1E3A", "#3B1F18" };
        static readonly string[] capColor = { "#2F6FD6", "#D92B2B", "#D92B2B" };
        string shown = "";

        public void Show(int doner, int[] drinks, bool hasJar, bool cutting, bool firstPerson, Transform chef, Transform view)
        {
            bool any = doner > 0 || hasJar || drinks[0] + drinks[1] + drinks[2] > 0;
            bool visible = firstPerson || chef.gameObject.activeSelf;
            tray.SetActive(any && !cutting && visible);
            hands.SetActive(firstPerson && !cutting);
            knife.SetActive(cutting);
            var parent = firstPerson ? view : chef;
            if (transform.parent != parent) transform.SetParent(parent, false);
            transform.localPosition = firstPerson ? new Vector3(0, -0.36f, 0.66f) : new Vector3(0, 1.04f, 0.4f);
            transform.localRotation = Quaternion.identity;
            if (cutting)
            {
                float k = Mathf.Sin(Time.time * 11);
                knife.transform.localPosition = new Vector3(0.22f, 0.08f + k * 0.14f, -0.05f);
                knife.transform.localRotation = Quaternion.Euler(k * 20, -8, 0);
            }
            for (int i = 0; i < wraps.Length; i++) wraps[i].SetActive(i < doner);
            jar.SetActive(hasJar);

            string key = drinks[0] + "," + drinks[1] + "," + drinks[2];
            if (key == shown) return;
            shown = key;
            int n = 0;
            foreach (var b in bottles) foreach (Transform child in b.transform) Destroy(child.gameObject);
            for (int kind = 0; kind < 3; kind++)
                for (int i = 0; i < drinks[kind] && n < bottles.Length; i++, n++)
                {
                    var b = bottles[n].transform;
                    Cyl(b, new Vector3(0, 0.07f, 0), 0.075f, 0.14f, drinkColor[kind]);
                    Cyl(b, new Vector3(0, 0.155f, 0), 0.04f, 0.03f, capColor[kind]);
                }
        }
    }
}
