using UnityEngine;
using System.Collections.Generic;

namespace UstaDoner
{
    public enum Drink { Ayran, Salgam, Kola }

    public class Customer : MonoBehaviour
    {
        public const float Patience = 75f, EatTime = 14f;
        public enum State { Coming, Waiting, Eating, Paying, Leaving }

        public State state;
        public Drink drink;
        public bool gotDoner, gotDrink;
        float waited, eaten, payWait;
        Table table;
        Game game;
        readonly Queue<Vector3> path = new Queue<Vector3>();
        SpriteRenderer face, bar;
        TextMesh order;
        Transform bubble;
        static Sprite[] faces;
        static Sprite dot;
        static readonly string[] looks = { "NerminTeyze", "RizaAmca", "Emre", "Selin", "Murat", "Ayse", "Elif", "Zeynep", "Efe" };
        Person person;
        public static readonly string[] DrinkName = { "Ayran", "Şalgam", "Kola" };

        public static Customer Spawn(Game game, Table table, Transform parent)
        {
            if (faces == null) { faces = new[] { Art.Face(0), Art.Face(1), Art.Face(2) }; dot = Art.Circle(); }
            // ayni kisi ayni anda iki kez gelmesin
            string look = looks[Random.Range(0, looks.Length)];
            for (int n = 0; n < 20 && game.world.tables.Exists(t => t.customer != null && t.customer.name == look); n++)
                look = looks[Random.Range(0, looks.Length)];
            var who = Person.Create(parent, look);
            var body = who.transform;
            var c = body.gameObject.AddComponent<Customer>();
            c.person = who;
            c.game = game; c.table = table; table.customer = c;
            c.drink = (Drink)Random.Range(0, 3);
            float side = Random.value < 0.5f ? -18 : 18;
            body.position = new Vector3(side, 0, -7);
            c.path.Enqueue(new Vector3(0, 0, -7));
            c.path.Enqueue(new Vector3(0, 0, -3.2f));
            c.path.Enqueue(new Vector3(table.pos.x, 0, -3.2f));
            c.path.Enqueue(table.pos + new Vector3(-1.1f, 0, 0.9f));
            c.path.Enqueue(table.pos + new Vector3(0, 0, 1f));
            who.pose = Person.Pose.Walk;
            c.Bubble();
            return c;
        }

        void Bubble()
        {
            bubble = new GameObject("Balon").transform;
            bubble.SetParent(transform, false);
            bubble.localPosition = new Vector3(0, 2.3f, 0);
            face = new GameObject("Yuz").AddComponent<SpriteRenderer>();
            face.transform.SetParent(bubble, false);
            face.transform.localScale = Vector3.one * 0.55f;
            bar = new GameObject("Sabir").AddComponent<SpriteRenderer>();
            bar.transform.SetParent(bubble, false);
            bar.sprite = dot;
            bar.transform.localPosition = new Vector3(0, -0.45f, 0);
            order = Art.Label(bubble, new Vector3(0, 0.75f, 0), "", 0.045f, Color.black);
            bubble.gameObject.SetActive(false);
        }

        public void UpdateOrderText()
        {
            string s = (gotDoner ? "" : "Tavuk Döner") + (gotDoner || gotDrink ? "" : "\n") + (gotDrink ? "" : DrinkName[(int)drink]);
            order.text = s;
        }

        void Update()
        {
            if (!game.Running) return;
            float dt = Time.deltaTime;
            if (path.Count > 0)
            {
                var target = path.Peek();
                var d = target - transform.position;
                if (d.sqrMagnitude > 0.01f)
                {
                    transform.position = Vector3.MoveTowards(transform.position, target, 3.2f * dt);
                    var flat = new Vector3(d.x, 0, d.z);
                    if (flat.sqrMagnitude > 0.001f) transform.rotation = Quaternion.LookRotation(flat);
                }
                else path.Dequeue();
                if (path.Count == 0)
                {
                    if (state == State.Coming)
                    {
                        state = State.Waiting;
                        transform.rotation = Quaternion.Euler(0, 180, 0);
                        person.pose = Person.Pose.Sit;
                        bubble.gameObject.SetActive(true);
                        UpdateOrderText();
                        game.Play(660);
                    }
                    else if (state == State.Leaving) Destroy(gameObject);
                }
            }
            else if (state == State.Waiting)
            {
                waited += dt;
                float r = waited / Patience;
                face.sprite = faces[r < 0.4f ? 0 : r < 0.7f ? 1 : 2];
                bar.color = r < 0.4f ? Color.green : r < 0.7f ? Color.yellow : Color.red;
                bar.transform.localScale = new Vector3(Mathf.Max(0.05f, 1 - r), 0.1f, 1);
                if (r > 0.7f) face.transform.localPosition = new Vector3(Mathf.Sin(Time.time * 30) * 0.05f, 0, 0);
                if (r >= 1f) { game.Missed(); Leave(); }
            }
            else if (state == State.Eating)
            {
                eaten += dt;
                if (eaten >= EatTime) { state = State.Paying; order.text = "HESAP!"; face.sprite = faces[0]; }
            }
            else if (state == State.Paying) payWait += dt; // odemeden kalkmaz

            if (bubble != null && Camera.main != null) bubble.rotation = Camera.main.transform.rotation;
        }

        // Tepsiden eksik olanlari alir. Bir sey verildiyse true.
        public bool Serve(ref int doner, int[] drinks)
        {
            if (state != State.Waiting) return false;
            bool gave = false;
            if (!gotDoner && doner > 0) { doner--; gotDoner = true; gave = true; }
            if (!gotDrink && drinks[(int)drink] > 0) { drinks[(int)drink]--; gotDrink = true; gave = true; }
            if (!gave) return false;
            UpdateOrderText();
            if (gotDoner && gotDrink)
            {
                state = State.Eating;
                face.sprite = faces[0];
                face.transform.localPosition = Vector3.zero;
                bar.gameObject.SetActive(false);
                table.plate = Models.Place(transform.parent, "rest/food_dinner", table.pos + new Vector3(0, 0.75f, 0), 0, false, 0.6f);
                bool hadPickle = table.pickle > 0;
                if (hadPickle) { table.pickle--; table.Refresh(); }
                tip = (hadPickle ? 15 : -10) + Mathf.RoundToInt(20 * Mathf.Clamp01(1 - waited / Patience));
            }
            return true;
        }

        int tip;
        public int Price => 120 + new[] { 25, 35, 45 }[(int)drink];
        public int Tip => Mathf.Max(0, tip);
        public bool Happy => tip >= 20;

        public void Leave()
        {
            state = State.Leaving;
            bar.gameObject.SetActive(false);
            order.text = "";
            table.customer = null;
            if (table.plate != null) Destroy(table.plate);
            person.pose = Person.Pose.Walk;
            transform.position = table.pos + new Vector3(-1.1f, 0, 0.9f);
            path.Enqueue(new Vector3(table.pos.x, 0, -3.2f));
            path.Enqueue(new Vector3(0, 0, -3.2f));
            path.Enqueue(new Vector3(0, 0, -7));
            path.Enqueue(new Vector3(Random.value < 0.5f ? -18 : 18, 0, -7));
        }
    }
}
