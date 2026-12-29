using UnityEngine;
/// Windows menyimpan ukuran jendela terakhir; paksa layar penuh tiap game dibuka (Alt+Enter tetap bisa mengubahnya).
static class LayarPenuh {
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Pasang() { if (Application.isEditor || Application.isBatchMode) return; var d = Screen.mainWindowDisplayInfo; Screen.SetResolution(d.width, d.height, FullScreenMode.FullScreenWindow); }
}
