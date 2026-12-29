using UnityEngine;
/// Balon kata 2D di atas kepala yang selalu menghadap kamera, muncul memantul lalu hilang.
public class Balon : MonoBehaviour {
    public Vector3 geser = new(.45f, 1.55f, 0); public float lama = 1.8f; public Renderer gambar;
    Transform ikut; float t = 99;
    public void Muncul(Transform siapa) { ikut = siapa; t = 0; }
    void LateUpdate() {
        t += Time.deltaTime; gambar.enabled = ikut && t < lama; if (!gambar.enabled) return;
        var c = Camera.main.transform; transform.position = ikut.position + c.right * geser.x + Vector3.up * geser.y;
        var goyang = Mathf.Floor(t * 8) % 2 * 4 - 2; transform.rotation = c.rotation * Quaternion.Euler(0, 0, goyang);
        transform.localScale = Vector3.one * (t < .15f ? Mathf.Lerp(0, 1.25f, t / .15f) : Mathf.Lerp(1.25f, 1, (t - .15f) / .12f) * Mathf.Clamp01((lama - t) / .15f));
    }
}
