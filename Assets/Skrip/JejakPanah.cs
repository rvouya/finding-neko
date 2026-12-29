using UnityEngine; using UnityEngine.AI;
/// Deretan panah di tanah, mengikuti jalur jalan kaki dari pemain ke tujuan.
public class JejakPanah : MonoBehaviour {
    public Transform dari, tujuan; public GameObject panah; public int jumlah = 14; public float jarak = .8f, mulai = .9f;
    Transform[] p; NavMeshPath jalur; Vector3[] c = { }; float hitung;
    void Awake() { jalur = new NavMeshPath(); p = new Transform[jumlah]; for (var i = 0; i < jumlah; i++) p[i] = Instantiate(panah, transform).transform; }
    void Update() {
        if ((hitung -= Time.deltaTime) <= 0 && tujuan) { hitung = .25f; if (Titik(dari.position, out var a) && Titik(tujuan.position, out var b)) NavMesh.CalculatePath(a, b, NavMesh.AllAreas, jalur); c = jalur.corners; }
        for (var i = 0; i < jumlah; i++) {
            Vector3 q = default, arah = default; var ada = tujuan && Sepanjang(mulai + i * jarak + Time.time * .8f % jarak, out q, out arah); p[i].gameObject.SetActive(ada);
            if (ada) { p[i].SetPositionAndRotation(q + Vector3.up * .04f, Quaternion.LookRotation(arah)); p[i].localScale = Vector3.one * Mathf.Lerp(1, .4f, (float)i / jumlah); }
        }
    }
    static bool Titik(Vector3 q, out Vector3 hasil) { var ok = NavMesh.SamplePosition(q, out var h, 3, NavMesh.AllAreas); hasil = h.position; return ok; }
    bool Sepanjang(float s, out Vector3 q, out Vector3 arah) {
        q = arah = default;
        for (var i = 1; i < c.Length; i++) { var l = Vector3.Distance(c[i - 1], c[i]); if (s <= l && l > .001f) { arah = (c[i] - c[i - 1]) / l; q = c[i - 1] + arah * s; return true; } s -= l; }
        return false;
    }
}
