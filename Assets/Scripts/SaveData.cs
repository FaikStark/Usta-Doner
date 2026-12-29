using UnityEngine;

namespace UstaDoner
{
    [System.Serializable]
    public class SaveData
    {
        public int day = 1, cash = 12000, debt = 50000, paidInstallments = 0, paidTowardNext = 0, lateDays = 0, reputation = 60;
        public int meat = 40, bread = 40, ayran = 24, salgam = 16, kola = 24, pickle = 60;

        public static readonly int[] DueDay = { 3, 6, 10, 14, 18 };
        public static readonly int[] Amount = { 5000, 7500, 10000, 12500, 15000 };

        public bool DebtDone => paidInstallments >= Amount.Length;
        public int NextRemaining => DebtDone ? 0 : Amount[paidInstallments] - paidTowardNext;

        // Taksitleri sirayla kapatir; erken ve kismi odeme serbest.
        public int Pay(int money)
        {
            money = Mathf.Min(money, cash, debt);
            if (money <= 0) return 0;
            cash -= money; debt -= money;
            int left = money;
            while (left > 0 && !DebtDone)
            {
                int part = Mathf.Min(left, NextRemaining);
                paidTowardNext += part; left -= part;
                if (NextRemaining == 0) { paidInstallments++; paidTowardNext = 0; lateDays = 0; }
            }
            return money;
        }

        const string Key = "ustadoner_save";
        public void Save() { PlayerPrefs.SetString(Key, JsonUtility.ToJson(this)); PlayerPrefs.Save(); }
        public static SaveData Load() => PlayerPrefs.HasKey(Key) ? JsonUtility.FromJson<SaveData>(PlayerPrefs.GetString(Key)) : new SaveData();
        public static bool Exists => PlayerPrefs.HasKey(Key);
        public static void Delete() => PlayerPrefs.DeleteKey(Key);
    }
}
