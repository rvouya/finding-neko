using System.Collections.Generic; using System.Linq; using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.SceneManagement; using UnityEngine.UI;
public enum Umpan { Ikan, Susu, Onigiri }
public class Sajian { public GameObject g; public Umpan jenis; }   // umpan yang tergeletak di jalan
/// Alur game: kumpulkan koin -> beli umpan di Lawson -> pancing kucing sambil menjauh -> tiga kali berhasil, dia percaya. Sekaligus mengisi antarmuka.
public class Permainan : MonoBehaviour {
    public static Permainan I; public const string Merah = "FF5A64";   // merah terang, terbaca di panel hitam
    static string Tuts(string t) => $"<color=#{Merah}>[{t}]</color> ";
    public Pemain pemain; public Kucing kucing; public JejakPanah jejak; public Petunjuk[] petunjuk; public Transform bulu, toko; public Transform[] koin; public GameObject[] modelUmpan; public Balon balon, balonKetemu;
    public GameObject panelMenu, panelHud, panelJeda, panelMenang, panelCatatan, panelToko; public Text teksTujuan, teksUang, teksAjakan, teksCatatan, teksToko; public Text teksBuku; public CanvasGroup grupTujuan, grupBantuan, grupCatatan, grupAjakan, grupTas; public Image[] ikonHati, ikonUmpan; public Sprite[] gambarUmpan;
    public int harga = 100, uang; public float koinMunculLagi = 45;
    public Umpan suka { get; private set; }  public readonly List<Umpan> tas = new(); public readonly List<Sajian> sajian = new();   public int hati { get; private set; }
    float sisaTujuan, sisaBantuan = 14, sisaCatatan, sisaHint, jedaHint; float[] koinHilang; bool main, jeda, belanja; string buku = "";
    static readonly string[] Nama = { "ikan", "susu", "onigiri" };
    static readonly string[] Sisa = { "Mangkuk kosong, bau amis. Ada sisik kecil menempel.", "Mangkuk kosong dengan kerak putih di dasarnya. Baunya manis.", "Ada butir nasi dan serpihan nori di mangkuk ini." };
    void Awake() { I = this; Time.timeScale = 1; suka = (Umpan)Random.Range(0, 3); koinHilang = new float[koin.Length]; }
    void Start() { bulu.position = Tanah(kucing.transform.position + (pemain.transform.position - kucing.transform.position).normalized * 2.2f); Tampil(panelMenu); Bebas(false); }
    static Vector3 Tanah(Vector3 p) => UnityEngine.AI.NavMesh.SamplePosition(p, out var h, 3, -1) ? h.position : p;
    // Dipanggil tombol di antarmuka
    public void Mulai() { main = true; Tampil(panelHud); Bebas(true); balon.Muncul(pemain.transform); Catat("Cari kucing di poster itu. Kumpulkan koin, beli umpan, lalu pancing dia."); }
    public void Lanjut() { jeda = false; Time.timeScale = 1; Tampil(panelHud); Bebas(true); }
    public void Ulang() => StartCoroutine(Nanti(() => SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex)));
    public void Keluar() => StartCoroutine(Nanti(Application.Quit));
    static System.Collections.IEnumerator Nanti(System.Action a) { yield return new WaitForSecondsRealtime(.25f); a(); }   // beri waktu bunyi tombolnya selesai
    public void Beli(int i) {
        if (tas.Count >= ikonUmpan.Length) { teksToko.text = "Tasmu penuh."; return; }
        if (uang < harga) { teksToko.text = $"Uangmu kurang. Satu umpan ¥{harga}."; return; }
        uang -= harga; Suara.Main("beli", .7f); tas.Add((Umpan)i); TutupToko(); Catat($"Kamu membeli {Nama[i]}. Pasang dengan F di dekat tempat sembunyi kucing.");
    }
    public void TutupToko() { belanja = false; panelToko.SetActive(false); Bebas(true); }
    void BukaToko() { Suara.I.Antarmuka("tekan"); belanja = true; panelToko.SetActive(true); teksToko.text = "Mau beli umpan apa?"; teksAjakan.text = ""; Bebas(false); }
    void Update() {
        var k = Keyboard.current; if (!main || k == null) return;
        if (k.escapeKey.wasPressedThisFrame) { Suara.I.Antarmuka("tekan"); if (belanja) { TutupToko(); return; } if (jeda) { Lanjut(); return; } jeda = true; Time.timeScale = 0; teksBuku.text = buku == "" ? "Belum ada petunjuk." : buku.TrimEnd(); Tampil(panelJeda); Bebas(false); }
        if (jeda) return;
        panelCatatan.SetActive((sisaCatatan -= Time.deltaTime) > 0); grupCatatan.alpha = Mathf.Clamp01(sisaCatatan * 3); Koin(); Hud(); Hint(k); if (belanja) return;
        var pos = pemain.transform.position; float Jarak(Transform t) => Vector3.Distance(t.position, pos);
        var p = petunjuk.Where(x => !x.sudah && Jarak(x.transform) < x.jarak).OrderBy(x => Jarak(x.transform)).FirstOrDefault(); var u = tas.Count < ikonUmpan.Length ? sajian.FirstOrDefault(x => x != kucing.incaran && Jarak(x.g.transform) < 1.3f) : null; var diToko = Jarak(toko) < 2; if (u != null && diToko && Jarak(toko) < Jarak(u.g.transform)) u = null;   // yang lebih dekat menang
        teksAjakan.text = pemain.Sibuk ? "" : u != null ? Tuts("E") + "Ambil lagi umpannya" : p ? Tuts("E") + "Periksa " + p.nama : diToko ? Tuts("E") + "Belanja di Lawson" + (tas.Count > 0 ? "   " + Tuts("F") + $"Pasang {Nama[(int)tas[0]]}" : "") : tas.Count > 0 ? Tuts("F") + $"Pasang {Nama[(int)tas[0]]} di sini" : "";
        if (pemain.Sibuk) return;
        if (k.eKey.wasPressedThisFrame) { if (u != null) { Suara.Main("taruh", .5f); tas.Add(u.jenis); Habis(u); } else if (p) { Suara.Main("kertas", .8f); p.sudah = true; var isi = Isi(p.catatan); buku += "• " + isi + "\n"; Catat(isi); pemain.Aksi(p.gerak, p.mulai, p.lama); balon.Muncul(pemain.transform); } else if (diToko) BukaToko(); }
        if (k.fKey.wasPressedThisFrame && tas.Count > 0) Pasang();
    }
    void Pasang() {
        var t = pemain.transform; var s = new Sajian { jenis = tas[0] }; tas.RemoveAt(0); s.g = Instantiate(modelUmpan[(int)s.jenis], Tanah(t.position + t.forward * .7f), t.rotation * Quaternion.Euler(0, 180, 0)); s.g.SetActive(true); Suara.Main("taruh", .6f); sajian.Add(s); pemain.Aksi("Looking_Through_Files_Low", 3, 1.2f);
        if (kucing.keadaan == Kucing.Keadaan.Kabur) Catat("Umpan terpasang. Dia masih kabur, tunggu sampai tenang."); else if (!kucing.Mencium(s)) Catat("Kucingnya tidak mencium dari sana. Taruh lebih dekat ke dia.");   // kalau tercium, Kucing sendiri yang memberi tahu saat mulai berjalan
    }
    public void Habis(Sajian s) { sajian.Remove(s); Destroy(s.g); }
    void Koin() {
        for (var i = 0; i < koin.Length; i++) {
            var g = koin[i].gameObject; if (!g.activeSelf) { if (Time.time > koinHilang[i]) g.SetActive(true); continue; }
            koin[i].Rotate(0, 140 * Time.deltaTime, 0, Space.World); if (Vector3.Distance(koin[i].position, pemain.transform.position + Vector3.up * .4f) < .75f) { uang += 100; Suara.Main("koin", .5f); g.SetActive(false); koinHilang[i] = Time.time + koinMunculLagi; }
        }
    }
    void Hud() {
        teksUang.text = "¥ " + uang; for (var i = 0; i < ikonUmpan.Length; i++) { ikonUmpan[i].enabled = i < tas.Count; if (i < tas.Count) ikonUmpan[i].sprite = gambarUmpan[(int)tas[i]]; } for (var i = 0; i < ikonHati.Length; i++) ikonHati[i].enabled = i < hati;
        var tujuan = kucing.keadaan switch {
            Kucing.Keadaan.Percaya => "Diam di tempat, dia mendekat", Kucing.Keadaan.Makan => "Dia makan. Jangan bergerak!", Kucing.Keadaan.Mendekat => kucing.Ragu ? "Dia ragu. Menjauh dari umpan" : "Ssst! Jaga jarak, jangan lari",
            _ => tas.Count > 0 ? "Pasang umpan di dekat kucing" : sajian.Count > 0 ? kucing.keadaan == Kucing.Keadaan.Tidur ? "Umpannya terlalu jauh dari kucing" : "Tunggu kucingnya tenang" : uang >= harga ? "Beli umpan di Lawson" : "Kumpulkan koin untuk beli umpan" };
        // Tujuan terang saat berubah, saat H ditekan, dan saat memancing; selebihnya meredup
        if (tujuan != teksTujuan.text) { teksTujuan.text = tujuan; sisaTujuan = 5; } sisaTujuan -= Time.deltaTime; sisaBantuan -= Time.deltaTime;
        var tegang = kucing.keadaan is Kucing.Keadaan.Mendekat or Kucing.Keadaan.Makan or Kucing.Keadaan.Percaya; void Pudar(CanvasGroup g, bool tampil, float redup = 0) => g.alpha = Mathf.MoveTowards(g.alpha, tampil ? 1 : redup, 3 * Time.deltaTime);
        Pudar(grupTujuan, tegang || sisaTujuan > 0, .85f); Pudar(grupBantuan, sisaBantuan > 0); Pudar(grupTas, tas.Count > 0); grupAjakan.alpha = teksAjakan.text == "" ? 0 : 1;
    }
    /// H: panah muncul 5 detik menuju langkah berikutnya, lalu istirahat 10 detik.
    void Hint(Keyboard k) {
        jedaHint -= Time.deltaTime; if (k.hKey.wasPressedThisFrame && jedaHint <= 0) { sisaHint = 5; jedaHint = 15; sisaTujuan = 5; }
        if ((sisaHint -= Time.deltaTime) <= 0) { jejak.tujuan = null; return; }
        jejak.tujuan = tas.Count > 0 || sajian.Count > 0 ? kucing.transform : uang >= harga ? toko : koin.Where(x => x.gameObject.activeSelf).OrderBy(x => Vector3.Distance(x.position, pemain.transform.position)).FirstOrDefault();
    }
    string Isi(string s) => s.Replace("{sisa}", Sisa[(int)suka]).Replace("{bukan}", Nama[((int)suka + 1) % 3]).Replace("{arah}", kucing.NamaTempat);
    /// Teks panjang dipecah dua baris yang seimbang.
    static string Lipat(string s) { if (s.Length < 72) return s; var i = s.IndexOf(' ', s.Length / 2); return i < 0 ? s : s[..i] + "\n" + s[(i + 1)..]; }
    public void Catat(string s) { s = Lipat(s); teksCatatan.text = s; sisaCatatan = 5; }
    /// Kucing selesai makan. Balik true kalau dia sudah percaya.
    public bool TambahHati() { hati++; Catat(hati == 1 ? "Dia mau makan! Tapi masih curiga. Pancing dia lagi." : hati == 2 ? "Dia mulai percaya. Sekali lagi!" : "Dia mendekat... jangan bergerak!"); return hati >= ikonHati.Length; }
    public void KucingKetemu() { main = false; Hud(); jejak.tujuan = null; teksTujuan.text = "Kucingnya ketemu!"; teksAjakan.text = ""; panelCatatan.SetActive(false); pemain.BisaGerak = false; if (pemain.OrangPertama) pemain.GantiPandangan(); pemain.Mainkan("Look_Around"); balonKetemu.Muncul(pemain.transform); Invoke(nameof(Menang), 2.5f); }
    void Menang() { Suara.Main("menang", .7f); Tampil(panelMenang); Bebas(false); }
    void Tampil(GameObject g) { foreach (var x in new[] { panelMenu, panelHud, panelJeda, panelMenang }) x.SetActive(x == g); }
    void Bebas(bool b) { pemain.BisaGerak = b; Cursor.lockState = b ? CursorLockMode.Locked : CursorLockMode.None; Cursor.visible = !b; }
}
