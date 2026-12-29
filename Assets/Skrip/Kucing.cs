using System.Collections; using System.Collections.Generic; using System.Linq; using UnityEngine; using UnityEngine.AI;
/// AI kucing jutek: tidur di tempat acak -> mencium umpan -> mendekat -> makan. Kabur kalau pemain berisik atau terlalu dekat; melengos kalau umpannya salah.
[RequireComponent(typeof(NavMeshAgent)), DefaultExecutionOrder(100)]   // setelah Pemain, supaya menempel di kepala tanpa telat satu frame
public class Kucing : MonoBehaviour {
    public enum Keadaan { Tidur, Mendekat, Makan, Pergi, Kabur, Percaya, Jinak }
    public Keadaan keadaan = Keadaan.Tidur;
    public Rect daerah; public Vector3[] tanda; public string[] namaTanda; public Animator anim; public Renderer kulit; public Material melek, merem; public ParticleSystem debu; public Balon balonNya, balonHuh; public AudioSource mulut;
    public float jarakCium = 18, jarakDengar = 8, batasPelan = .9f, lamaMakan = 5, tinggiKepala = .22f, lajuJalan = .9f, lajuLari = 4.6f, lajuTrot = 2.4f;
    public float[] jarakAman = { 3.2f, 2.4f, 1.6f };   // makin percaya, makin boleh dekat
    public string NamaTempat { get { var i = Enumerable.Range(0, tanda.Length).OrderBy(x => Vector3.Distance(tanda[x], tempat)).First(); var dx = tempat.x - tanda[i].x; return (Mathf.Abs(dx) < 4 ? "dekat " : dx < 0 ? "ujung jalan setelah " : "ujung jalan sebelum ") + namaTanda[i]; } }
    Pemain pemain; NavMeshAgent agen; float lama, terganggu, cariLagi, kunyah, meong = 4, jeda, bosan; Vector3 tempat; readonly Queue<Vector3> rute = new(); readonly List<Vector3> bekas = new(); bool nempel; string gaya;
    const float KlipJalan = .38f, KlipLari = 1.98f;   // laju asli animasi (m/detik), supaya kaki tidak selip
    public Sajian incaran { get; private set; }  public bool Ragu { get; private set; }
    Permainan P => Permainan.I;
    void Awake() { agen = GetComponent<NavMeshAgent>(); pemain = FindAnyObjectByType<Pemain>(); agen.Warp(transform.position); tempat = TempatBaru(99, transform.position, 14); agen.Warp(tempat); Ganti(Keadaan.Tidur); }
    float Rute(Vector3 ke) { var j = new NavMeshPath(); if (!agen.enabled || !agen.CalculatePath(ke, j) || j.status != NavMeshPathStatus.PathComplete) return 999; var d = 0f; for (var i = 1; i < j.corners.Length; i++) d += Vector3.Distance(j.corners[i - 1], j.corners[i]); return d; }
    public bool Mencium(Sajian s) => Rute(s.g.transform.position) < jarakCium;
    /// Umpan terdekat yang tercium, atau null.
    Sajian Endus() => P.sajian.Where(s => Vector3.Distance(s.g.transform.position, transform.position) < jarakCium).Select(s => (s, d: Rute(s.g.transform.position))).Where(x => x.d < jarakCium).OrderBy(x => x.d).FirstOrDefault().s;
    void HadapKe(Vector3 p) { p -= transform.position; p.y = 0; transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(p), 1 - Mathf.Exp(-6 * Time.deltaTime)); }
    void Update() {
        if (keadaan == Keadaan.Jinak) return;
        if (keadaan is (Keadaan.Mendekat or Keadaan.Makan) && !incaran.g) Ganti(Keadaan.Pergi);   // umpannya hilang
        var laju = agen.velocity.magnitude; if (keadaan == Keadaan.Tidur) Gaya("Tidur", .5f); else if (keadaan == Keadaan.Makan) { Gaya("Makan", .35f); HadapKe(incaran.g.transform.position); } else if (jeda > 0 && laju < .1f) Gaya("Duduk", .35f); else if (Ragu && laju < .1f) { Gaya("Duduk", .35f); HadapKe(pemain.transform.position); } else Gaya(laju > (gaya == "Lari" ? 1.05f : 1.25f) ? "Lari" : laju > .06f ? "Jalan" : "Diam", .2f);
        anim.speed = gaya == "Lari" ? Mathf.Max(laju / KlipLari, .5f) : gaya == "Jalan" ? laju / KlipJalan : 1;
        var jarak = Vector3.Distance(transform.position, pemain.transform.position); lama += Time.deltaTime;
        // Diberi waktu 0,3 detik supaya sentuhan tombol sekejap tidak langsung menggagalkan
        var aman = jarakAman[Mathf.Min(P.hati, 2)]; var lariDekat = jarak < jarakDengar && (pemain.Laju > 2.6f || pemain.Melompat); var gerakDekat = jarak < 5 && pemain.Laju > batasPelan;
        if (keadaan == Keadaan.Makan || keadaan == Keadaan.Mendekat && !agen.pathPending && agen.remainingDistance < 1.5f) JauhiTepi();
        terganggu = keadaan switch { Keadaan.Tidur => lariDekat || jarak < 2.2f && pemain.Laju > batasPelan, Keadaan.Mendekat => lama > 2.5f && (lariDekat || jarak < aman * .55f), Keadaan.Makan => lariDekat || gerakDekat || jarak < aman * .55f, Keadaan.Pergi => lama > 3 && lariDekat, _ => false } ? terganggu + Time.deltaTime : 0; var kaget = terganggu > .3f;
        switch (keadaan) {
            case Keadaan.Tidur:
                if (kaget) { P.Catat("Dia kaget dan lari! Dekati pelan-pelan."); Ganti(Keadaan.Kabur); break; }
                if (lama > .6f && Tercium()) break;
                if (lama > bosan && jarak > 7) { Ganti(Keadaan.Pergi); break; }   // bosan: pindah sendiri walau tidak diganggu
                if (jarak < 12 && (meong -= Time.deltaTime) < 0) { meong = 14; balonNya.Muncul(transform); Suara.Main("meong1", 1, mulut); }
                break;
            case Keadaan.Mendekat:
                if (kaget) { P.Catat("Dia kaget dan lari! Jaga jarak dan jangan lari-larian."); Ganti(Keadaan.Kabur); break; }
                // Tidak kabur kalau pemain masih di dekat umpan, cuma duduk menunggu dia pergi
                Ragu = Vector3.Distance(pemain.transform.position, incaran.g.transform.position) < aman * .85f && jarak < aman + 1.2f; agen.isStopped = Ragu; agen.speed = agen.remainingDistance > 3 ? lajuTrot : lajuJalan;
                if (!Ragu && Sampai(.56f)) { if (incaran.jenis == P.suka) { P.Catat("Dia makan! Jangan bergerak."); Ganti(Keadaan.Makan); } else { P.Catat("Dia mengendus, lalu melengos. Bukan itu kesukaannya."); balonHuh.Muncul(transform); Suara.Main("meong2", 1, mulut); P.Habis(incaran); Ganti(Keadaan.Pergi); } }
                break;
            case Keadaan.Makan:
                if ((kunyah -= Time.deltaTime) < 0) { kunyah = 1.6f; Suara.Main("makan", 1, mulut); }
                if (kaget) { P.Catat("Umpannya dibawa kabur! Lain kali jangan bergerak."); P.Habis(incaran); Ganti(Keadaan.Kabur); }
                else if (lama > lamaMakan) { P.Habis(incaran); Ganti(P.TambahHati() ? Keadaan.Percaya : Keadaan.Pergi); }
                break;
            case Keadaan.Pergi: case Keadaan.Kabur:
                if (kaget) { P.Catat("Dia kaget dan lari! Dekati pelan-pelan."); Ganti(Keadaan.Kabur); break; }
                if (keadaan == Keadaan.Pergi && lama > 3 && Tercium()) break;
                if (jeda > 0) { if ((jeda -= Time.deltaTime) <= 0) agen.SetDestination(rute.Dequeue()); }
                else if (Sampai(keadaan == Keadaan.Kabur && rute.Count > 0 ? 1.2f : .25f)) { if (rute.Count == 0) Ganti(Keadaan.Tidur); else if (keadaan == Keadaan.Pergi) jeda = Random.Range(1f, 3f); else agen.SetDestination(rute.Dequeue()); }
                break;
            case Keadaan.Percaya:
                if ((cariLagi -= Time.deltaTime) < 0 && NavMesh.SamplePosition(pemain.transform.position, out var dekat, 4, -1)) { cariLagi = .5f; agen.SetDestination(dekat.position); }   // tidak tiap frame: jalurnya tidak akan sempat jadi
                if (jarak < 1.1f || jarak < 3 && lama > 1 && Sampai(.3f)) Ganti(Keadaan.Jinak);   // pemain bisa berdiri di luar navmesh, mepet tembok
                break;
        }
    }
    bool Sampai(float d) => lama > .2f && !agen.pathPending && agen.remainingDistance < d;
    void Gaya(string n, float campur) { if (gaya == n) return; if (gaya == null) anim.Play(n); else anim.CrossFadeInFixedTime(n, campur); gaya = n; var b = kulit.sharedMaterials; for (var i = 0; i < b.Length; i++) if (b[i] == melek || b[i] == merem) b[i] = n == "Tidur" ? merem : melek; kulit.sharedMaterials = b; }
    void Ganti(Keadaan k) {
        keadaan = k; lama = terganggu = cariLagi = 0; Ragu = false; if (agen.isOnNavMesh) agen.isStopped = false; if (k is not (Keadaan.Mendekat or Keadaan.Makan)) incaran = null; if (k == Keadaan.Jinak) { agen.enabled = false; StartCoroutine(Lompat()); P.KucingKetemu(); return; }
        agen.speed = k == Keadaan.Kabur ? lajuLari : lajuJalan * (k == Keadaan.Pergi ? Random.Range(1.3f, 1.8f) : k == Keadaan.Percaya ? 1.5f : 1); jeda = 0; if (k == Keadaan.Tidur) bosan = Random.Range(25f, 55f); agen.stoppingDistance = k == Keadaan.Mendekat ? .5f : 0;
        if (k == Keadaan.Mendekat) { agen.speed = lajuTrot; agen.SetDestination(incaran.g.transform.position); }
        if (k is Keadaan.Kabur or Keadaan.Pergi) { Rencanakan(k == Keadaan.Kabur); if (k == Keadaan.Kabur) { debu.Play(); Suara.Main("kabur", 1, mulut); Suara.Main("meong2", 1, mulut); } }
        if (k == Keadaan.Makan) { agen.ResetPath(); kunyah = .3f; }
    }
    /// Tempat tidur baru di mana saja di trotoar atau dekat van: datar, tidak di dekat pemain, bukan salah satu dari tiga tempat terakhir. Lebih suka yang terhalang dari pandangan pemain, tapi tidak selalu.
    Vector3 TempatBaru(float terjauh, Vector3 dari, float dariPemain = 8) {
        var mata = pemain.transform.position + Vector3.up * 1.2f; var pilihan = transform.position; var terbaik = -9f; var cocok = 0;
        for (var i = 0; i < 300 && cocok < 8; i++) {
            var q = new Vector3(Random.Range(daerah.xMin, daerah.xMax), .1f, Random.Range(daerah.yMin, daerah.yMax)); if (Mathf.Abs(q.z) < 2.9f && Vector3.Distance(q, tanda[^1]) > 4) continue;   // tidak tidur di tengah jalan, kecuali di dekat van (tanda terakhir)
            if (!NavMesh.SamplePosition(q, out var h, .4f, NavMesh.AllAreas) || Vector3.Distance(h.position, pemain.transform.position) < dariPemain || Vector3.Distance(h.position, P.toko.position) < 2.5f || bekas.Any(b => Vector3.Distance(b, h.position) < 6) || !Datar(h.position)) continue;
            var j = new NavMeshPath(); if (Rute(h.position) > terjauh || !NavMesh.CalculatePath(dari, h.position, NavMesh.AllAreas, j)) continue;
            cocok++; var nilai = Random.value + (Physics.Linecast(mata, h.position + Vector3.up * .3f, ~(1 << gameObject.layer | 1 << 2)) ? .4f : 0) - (Lewat(j.corners) < 3 ? 2 : 0); if (nilai > terbaik) { terbaik = nilai; pilihan = h.position; }
        }
        bekas.Add(pilihan); if (bekas.Count > 3) bekas.RemoveAt(0); return pilihan;
    }
    /// Jarak terdekat sebuah jalur ke pemain, supaya dia tidak kabur melewati kaki pemain.
    float Lewat(Vector3[] c) { var d = 99f; for (var i = 1; i < c.Length; i++) { var ab = c[i] - c[i - 1]; var u = Mathf.Clamp01(Vector3.Dot(pemain.transform.position - c[i - 1], ab) / Mathf.Max(ab.sqrMagnitude, .001f)); d = Mathf.Min(d, Vector3.Distance(c[i - 1] + ab * u, pemain.transform.position)); } return d; }
    static bool Datar(Vector3 p) { float a = 9, b = -9; for (var i = 0; i < 8; i++) { if (!Physics.Raycast(p + Quaternion.Euler(0, i * 45, 0) * Vector3.forward * .35f + Vector3.up * .5f, Vector3.down, out var t, 1, ~(1 << 6 | 1 << 2))) return false; a = Mathf.Min(a, t.point.y); b = Mathf.Max(b, t.point.y); } return b - a < .04f; }
    /// Persinggahan sebelum tempat tidur. Kabur: menjauh dulu ke arah acak, jadi arah larinya tidak membocorkan tujuannya. Pergi: mampir 0-2 kali.
    void Rencanakan(bool kabur) {
        rute.Clear(); jeda = 0; if (!kabur) tempat = TempatBaru(24, transform.position); var jauh = transform.position - pemain.transform.position; jauh.y = 0; var mampir = kabur ? 1 : Random.Range(0, 3);
        for (var i = 0; i < 12 && rute.Count < mampir; i++) {
            var q = kabur ? transform.position + Quaternion.Euler(0, Random.Range(-75f, 75f), 0) * jauh.normalized * Random.Range(4f, 8f) : Vector3.Lerp(transform.position, tempat, (rute.Count + Random.Range(.5f, 1)) / (mampir + 1)) + new Vector3(Random.Range(-2f, 2f), 0, Random.Range(-2.5f, 2.5f));
            if (NavMesh.SamplePosition(q, out var h, .8f, NavMesh.AllAreas) && Rute(h.position) < 30) rute.Enqueue(h.position);
        }
        if (kabur) tempat = TempatBaru(60, rute.Count > 0 ? rute.Peek() : transform.position);
        rute.Enqueue(tempat); agen.SetDestination(rute.Dequeue());
    }
    bool Tercium() {
        if (P.sajian.Count == 0 || (cariLagi -= Time.deltaTime) >= 0) return false; cariLagi = .3f; if ((incaran = Endus()) == null) return false;
        P.Catat("Dia mencium umpanmu! Menjauh pelan-pelan, lalu diam."); balonNya.Muncul(transform); Suara.Main("meong3", .9f, mulut); Ganti(Keadaan.Mendekat); return true;
    }
    /// Ancang-ancang, lompat rendah ke kepala pemain, lalu ikut kepalanya.
    IEnumerator Lompat() {
        var m = anim.transform; var dari = transform.position; var putar = transform.rotation; var hadap = pemain.transform.position - dari; hadap.y = 0; var tuju = Quaternion.LookRotation(hadap); var jongkok = new Vector3(1.05f, .86f, 1.05f); anim.speed = 1; Gaya("Duduk", .25f);
        for (var t = 0f; t < .4f; t += Time.deltaTime) { var u = Mathf.SmoothStep(0, 1, t / .4f); m.localScale = Vector3.Lerp(Vector3.one, jongkok, u); transform.rotation = Quaternion.Slerp(putar, tuju, u); yield return null; }
        Gaya("Lari", .1f); anim.speed = .7f;
        for (var t = 0f; t < .55f; t += Time.deltaTime) {
            var u = t / .55f; if (u > .6f) { Gaya("Duduk", .25f); anim.speed = 1; }
            var ke = pemain.kepala.position + Vector3.up * tinggiKepala; transform.position = Vector3.Lerp(dari, ke, u) + Vector3.up * (1.2f * u * (1 - u)); transform.rotation = Quaternion.Slerp(tuju, pemain.transform.rotation, u); m.localScale = Vector3.Lerp(jongkok, Vector3.one, u * 3); yield return null;
        }
        debu.Play(); Suara.Main("meong3", 1, mulut); m.localScale = Vector3.one; nempel = true;
    }
    /// Geser menyamping kalau satu sisi badannya masuk ke tepi trotoar.
    void JauhiTepi() {
        if (!Tanah(0, out var t)) return; bool Beda(float s) => Tanah(.2f, out var y, s) && Mathf.Abs(y - t) > .05f;
        var kiri = Beda(-.2f); var kanan = Beda(.2f); if (kiri != kanan) agen.Move(transform.right * ((kiri ? .4f : -.4f) * Time.deltaTime));
    }
    bool Tanah(float maju, out float y, float samping = 0) { var ada = Physics.Raycast(transform.position + transform.forward * maju + transform.right * samping + Vector3.up * .4f, Vector3.down, out var t, 1, ~(1 << gameObject.layer | 1 << 2)); y = t.point.y; return ada; }
    void LateUpdate() {
        // Navmesh melayang beberapa cm di atas jalan: turunkan badannya ke tanah, miringkan kalau kaki depan dan belakang beda tinggi (tepi trotoar)
        var m = anim.transform; var h = 1 - Mathf.Exp(-14 * Time.deltaTime);
        if (agen.enabled && Tanah(.25f, out var depan) && Tanah(-.25f, out var belakang)) { m.localPosition = Vector3.Lerp(m.localPosition, Vector3.up * ((depan + belakang) / 2 - transform.position.y), h); m.localRotation = Quaternion.Slerp(m.localRotation, Quaternion.Euler(Mathf.Atan2(belakang - depan, .5f) * Mathf.Rad2Deg, 0, 0), h); }
        else if (!agen.enabled) { m.localPosition = Vector3.MoveTowards(m.localPosition, Vector3.zero, .4f * Time.deltaTime); m.localRotation = Quaternion.Slerp(m.localRotation, Quaternion.identity, h); }
        if (nempel) transform.SetPositionAndRotation(pemain.kepala.position + Vector3.up * tinggiKepala, pemain.transform.rotation);
    }
}
