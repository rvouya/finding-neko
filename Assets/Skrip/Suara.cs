using System.Collections.Generic; using System.Linq; using UnityEngine;
/// Memutar suara menurut nama berkas di Assets/Suara. Nama bernomor (langkah1, langkah2, ...) dipilih acak dengan memanggil "langkah".
public class Suara : MonoBehaviour {
    public static Suara I; public AudioClip[] klip; public AudioSource datar;
    public readonly Dictionary<string, int> jumlah = new();   // berapa kali tiap berkas diputar, dipakai UjiMain
    void Awake() => I = this;
    /// Tanpa sumber: terdengar sama di mana pun. Dengan sumber (kucing): arah dan jaraknya terdengar.
    public static void Main(string nama, float keras = 1, AudioSource dari = null) {
        var L = I.klip.Where(k => k.name.TrimEnd('1', '2', '3', '4') == nama || k.name == nama).ToArray(); var c = L[Random.Range(0, L.Length)];
        (dari ? dari : I.datar).PlayOneShot(c, keras); I.jumlah[c.name] = I.jumlah.GetValueOrDefault(c.name) + 1;
    }
    public void Antarmuka(string nama) => Main(nama, .5f);   // dipanggil tombol
}
