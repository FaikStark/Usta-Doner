using UnityEngine;
using System.Collections.Generic;

namespace UstaDoner
{
    // Kodla uretilen ses efektleri.
    public static class Sfx
    {
        const int Rate = 22050;
        static readonly Dictionary<string, AudioClip> cache = new Dictionary<string, AudioClip>();
        static System.Random rnd = new System.Random(7);

        static float Noise() => (float)rnd.NextDouble() * 2 - 1;
        static float Sine(float f, float t) => Mathf.Sin(2 * Mathf.PI * f * t);

        static AudioClip Make(string name, float seconds, System.Func<float, float> wave)
        {
            var data = new float[(int)(Rate * seconds)];
            for (int i = 0; i < data.Length; i++) data[i] = Mathf.Clamp(wave((float)i / Rate), -1, 1);
            var clip = AudioClip.Create(name, data.Length, 1, Rate, false);
            clip.SetData(data, 0);
            return cache[name] = clip;
        }

        public static AudioClip Get(string name)
        {
            if (cache.TryGetValue(name, out var c)) return c;
            float low = 0;
            switch (name)
            {
                case "coin": return Make(name, 0.5f, t => (Sine(t < 0.08f ? 988 : 1319, t) + 0.3f * Sine(2637, t)) * 0.3f * Mathf.Exp(-6 * t));
                case "cash": return Make(name, 0.45f, t => (t < 0.09f ? Noise() * 0.25f : (Sine(1568, t) + Sine(2093, t)) * 0.18f) * Mathf.Exp(-5 * t));
                case "cut": return Make(name, 0.6f, t => { low += (Noise() - low) * 0.55f; return (Noise() - low) * 0.35f * Mathf.Max(0, Sine(5, t)); });
                case "bell": return Make(name, 1.0f, t => (Sine(880, t) + 0.6f * Sine(1760, t) + 0.3f * Sine(2794, t)) * 0.2f * Mathf.Exp(-4 * t));
                case "angry": return Make(name, 0.6f, t => Mathf.Sign(Sine(150 - 60 * t, t)) * 0.16f * (1 - t / 0.6f));
                case "horn": return Make(name, 0.18f, t => (Mathf.Sign(Sine(392, t)) + Mathf.Sign(Sine(494, t))) * 0.1f);
                case "motor": return Make(name, 1f, t => { low += (Noise() - low) * 0.1f; return Sine(55, t) * 0.25f + Sine(110, t) * 0.14f + Mathf.Sign(Sine(27, t)) * 0.05f + low * 0.15f; });
                case "sokak": return Make(name, 8f, t =>
                {
                    low += (Noise() - low) * 0.02f;
                    float bird = 0, m = t % 2.7f;
                    if (m < 0.35f) bird = Sine(2600 + 700 * Sine(14, m), m) * 0.05f * Sine(1.43f, m);
                    return low * 0.45f * Mathf.Min(1, Mathf.Min(t, 8 - t) * 4) + bird;
                });
                default: return Make("pop", 0.12f, t => Sine(420 + 2200 * t, t) * 0.3f * (1 - t / 0.12f));
            }
        }
    }
}
