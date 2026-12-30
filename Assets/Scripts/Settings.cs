using UnityEngine;

namespace UstaDoner
{
    public enum CamMode { Third, First, Top }

    public static class Settings
    {
        static int Get(string k, int d) => PlayerPrefs.GetInt("ayar_" + k, d);
        static void Set(string k, int v) { PlayerPrefs.SetInt("ayar_" + k, v); PlayerPrefs.Save(); }

        public static int Volume { get => Get("ses", 8); set { Set("ses", Mathf.Clamp(value, 0, 10)); Apply(); } }
        public static bool DriveButtons { get => Get("surus", 1) == 1; set => Set("surus", value ? 1 : 0); }
        public static CamMode Camera { get => (CamMode)Get("kamera", 0); set => Set("kamera", (int)value); }
        public static int CamSpeed { get => Get("kamhiz", 5); set => Set("kamhiz", Mathf.Clamp(value, 1, 10)); }
        public static bool DoubleHorn { get => Get("korna", 1) == 1; set => Set("korna", value ? 1 : 0); }
        public static int Graphics { get => Get("grafik", 2); set { Set("grafik", Mathf.Clamp(value, 0, 2)); Apply(); } }
        public static bool Fps60 { get => Get("fps", 1) == 1; set { Set("fps", value ? 1 : 0); Apply(); } }
        public static bool Shadows { get => Get("golge", 1) == 1; set { Set("golge", value ? 1 : 0); Apply(); } }
        public static int UiSize { get => Get("arayuz", 1); set => Set("arayuz", Mathf.Clamp(value, 0, 2)); }
        public static bool ShowFps { get => Get("fpsgoster", 0) == 1; set => Set("fpsgoster", value ? 1 : 0); }

        static int nativeW, nativeH;

        public static void Apply()
        {
            if (nativeW == 0) { nativeW = Screen.width; nativeH = Screen.height; }
            AudioListener.volume = Volume / 10f;
            Application.targetFrameRate = Fps60 ? 60 : 30;
            int g = Graphics;
            float scale = g == 0 ? 0.55f : g == 1 ? 0.75f : 1f;
            // cok yuksek cozunurluklu ekranlarda 1080 satirdan fazlasi cizilmez
            float limit = Mathf.Min(1f, 1080f / Mathf.Max(1, nativeH));
            Screen.SetResolution(Mathf.RoundToInt(nativeW * scale * limit), Mathf.RoundToInt(nativeH * scale * limit), true);
            QualitySettings.shadows = !Shadows || g == 0 ? ShadowQuality.Disable : g == 1 ? ShadowQuality.HardOnly : ShadowQuality.All;
            QualitySettings.shadowResolution = g == 2 ? ShadowResolution.High : ShadowResolution.Medium;
            QualitySettings.shadowDistance = g == 2 ? 45 : 28;
            QualitySettings.antiAliasing = g == 2 ? 4 : g == 1 ? 2 : 0;
        }
    }
}
